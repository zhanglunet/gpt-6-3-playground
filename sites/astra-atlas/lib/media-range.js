import sizes from './movie-sizes.json';

// Browsers (including WebKit) ask for the first two bytes and then seek by byte.
// The Pages asset binding can return the entire file, even for a Range request.
export function byteRange(value, length) {
  const match = /^bytes=(\d*)-(\d*)$/i.exec(value.trim());
  if (!match || (!match[1] && !match[2])) return null;
  const start = match[1] ? Number(match[1]) : Math.max(0, length - Number(match[2]));
  const end = match[1] && match[2] ? Math.min(length - 1, Number(match[2])) : length - 1;
  if (start >= length || start > end) return { unsatisfiable: true };
  return { start, end };
}

// Seeking and switching clips cancel the previous response. The client has
// already gone away in this case, so only propagate unexpected stream errors.
function keepStream(context, operation) {
  context.waitUntil(operation.catch(error => {
    if (context.request.signal.aborted || error?.name === 'AbortError' ||
        error?.message === 'Network connection lost.') return;
    throw error;
  }));
}

// Avoid buffering a whole film in a worker per viewer. FixedLengthStream gives
// the browser a correct Content-Length even for a partial streamed response.
function sliceStream(context, body, start, end, total) {
  const { readable, writable } = new FixedLengthStream(end - start + 1);
  if (start === 0 && end === total - 1) {
    keepStream(context, body.pipeTo(writable));
    return readable;
  }
  let offset = 0;
  const slice = new TransformStream({
    transform(chunk, controller) {
      const next = offset + chunk.byteLength;
      if (next > start) {
        controller.enqueue(chunk.subarray(Math.max(start - offset, 0), end - offset + 1));
      }
      offset = next;
      if (offset > end) controller.terminate();
    }
  });
  keepStream(context, body.pipeThrough(slice).pipeTo(writable));
  return readable;
}

export async function serveMovie(context) {
  const { request } = context;
  const response = await context.next();
  // Some versions of the Pages binding omit Content-Length for streamed assets.
  const total = Number(response.headers.get('Content-Length')) || sizes[new URL(request.url).pathname];
  if (response.status !== 200 || !Number.isSafeInteger(total) || total < 1 ||
      !response.headers.get('Content-Type')?.startsWith('video/mp4') ||
      response.headers.has('Content-Encoding')) return response;

  const headers = new Headers(response.headers);
  headers.set('Accept-Ranges', 'bytes');
  headers.set('Content-Length', String(total));
  const ifRange = request.headers.get('If-Range');
  const valid = !ifRange || ifRange === headers.get('ETag') || ifRange === headers.get('Last-Modified');
  const range = valid && request.method === 'GET' && byteRange(request.headers.get('Range') || '', total);
  if (!range) {
    return new Response(response.body, { headers });
  }
  if (range.unsatisfiable) {
    headers.set('Content-Range', 'bytes */' + total);
    headers.delete('Content-Length');
    keepStream(context, response.body.cancel());
    return new Response(null, { status: 416, headers });
  }

  const { start, end } = range;
  headers.set('Content-Range', `bytes ${start}-${end}/${total}`);
  headers.set('Content-Length', String(end - start + 1));
  const body = sliceStream(context, response.body, start, end, total);
  return new Response(body, { status: 206, headers });
}
