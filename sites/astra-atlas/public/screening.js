// The HTML video controls keep the films playable if the catalogue cannot load.
(() => {
  const reels = [...document.querySelectorAll('.film video')];
  function pauseOtherFilms(active) {
    for (const video of reels) {
      if (video !== active && !video.paused) video.pause();
    }
  }

  // A native control, a keyboard action and the catalogue dialog all share this rule.
  document.addEventListener('play', event => {
    if (event.target instanceof HTMLVideoElement) pauseOtherFilms(event.target);
  }, true);
  document.getElementById('modal').addEventListener('beforetoggle', event => {
    if (event.newState === 'open') pauseOtherFilms();
  });

  for (const video of reels) {
    const film = video.closest('.film');
    const button = film.querySelector('.film-play');
    const status = film.querySelector('.film-status');
    const label = video.getAttribute('aria-label');
    let attempt = 0;
    let loadingTimer;

    function message(text = '') {
      clearTimeout(loadingTimer);
      status.textContent = text;
    }

    function showPoster(action) {
      button.setAttribute('aria-label', action + label);
      button.hidden = false;
      video.controls = false;
      film.classList.add('ready');
    }

    function showControls() {
      if (button.hidden && video.controls) return;
      const focus = document.activeElement === button;
      button.hidden = true;
      video.controls = true;
      film.classList.add('expanded');
      // The compact square comparison expands to full column width on phones.
      if (video.getBoundingClientRect().bottom > window.innerHeight) {
        video.scrollIntoView({ block: 'nearest' });
      }
      if (focus) video.focus({ preventScroll: true });
    }

    function failed() {
      attempt++;
      showPoster('重试播放');
      message('暂时无法播放。请点击重试，或打开高清原片。');
    }

    function buffering() {
      message();
      loadingTimer = setTimeout(() => {
        if (!video.paused && video.readyState < 3) message('视频加载中…');
      }, 1200);
    }

    video.addEventListener('error', failed);
    video.addEventListener('waiting', buffering);
    video.addEventListener('playing', () => { showControls(); message(); });
    video.addEventListener('pause', () => message());
    video.addEventListener('ended', () => {
      const focus = document.activeElement === video;
      showPoster('重新播放');
      message();
      if (focus) button.focus({ preventScroll: true });
    });
    button.addEventListener('click', async () => {
      const current = ++attempt;
      pauseOtherFilms(video);
      if (video.error) video.load();
      if (video.ended) video.currentTime = 0;
      showControls();
      buffering();
      try {
        await video.play();
      } catch (error) {
        if (current !== attempt || error.name === 'AbortError') return;
        if (error.name === 'NotAllowedError') {
          message('请使用视频内的播放键。');
        } else {
          failed();
        }
      }
    });
    showPoster('播放');
  }
})();
