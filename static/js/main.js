(function () {
  'use strict';

  // ========== UPLOAD PAGE ==========
  function initUploadForm() {
    var fileInput = document.getElementById('tiktokFile');
    var form = document.getElementById('uploadForm');
    
    if (fileInput && form) {
      fileInput.addEventListener('change', function () {
        if (this.files.length > 0) form.submit();
      });
    }
  }

  // ========== SLIDESHOW PAGE ==========
  function initSlideshow() {
    var carouselEl = document.getElementById('summaryCarousel');
    if (!carouselEl || typeof bootstrap === 'undefined') return;

    var carousel = bootstrap.Carousel.getOrCreateInstance(carouselEl);
    var slides = carouselEl.querySelectorAll('.carousel-item');
    var skipBtn = document.getElementById('skipBtn');
    var finishBtn = document.getElementById('finishBtn');
    var slideshowView = document.getElementById('slideshowView');
    var analysisView = document.getElementById('analysisView');

    function showAnalysis() {
      if (slideshowView) slideshowView.style.display = 'none';
      if (analysisView) analysisView.style.display = 'block';
      if (skipBtn) skipBtn.style.display = 'none';
      document.body.classList.remove('slideshow-body');
    }

    function animateNumbers(container) {
      container.querySelectorAll('.animate-num').forEach(function (el) {
        var target = parseInt(el.dataset.target || el.innerText.replace(/,/g, ''), 10);
        if (isNaN(target)) return;
        
        el.dataset.target = target;
        var startTime = null;
        var duration = 1500;

        function step(timestamp) {
          if (!startTime) startTime = timestamp;
          var progress = Math.min((timestamp - startTime) / duration, 1);
          var ease = 1 - Math.pow(1 - progress, 3);
          el.innerText = Math.floor(target * ease).toLocaleString();
          
          if (progress < 1) {
            requestAnimationFrame(step);
          } else {
            el.innerText = target.toLocaleString();
          }
        }
        requestAnimationFrame(step);
      });
    }

    // Animate first slide
    var activeSlide = carouselEl.querySelector('.carousel-item.active');
    if (activeSlide) animateNumbers(activeSlide);

    // Handle slide changes
    carouselEl.addEventListener('slid.bs.carousel', function (e) {
      animateNumbers(e.relatedTarget);
      if (e.to === slides.length - 1) carousel.pause();
    });

    // Button handlers
    if (skipBtn) skipBtn.addEventListener('click', showAnalysis);
    if (finishBtn) finishBtn.addEventListener('click', showAnalysis);
  }

  // ========== INIT ==========
  document.addEventListener('DOMContentLoaded', function () {
    initUploadForm();
    initSlideshow();
  });
})();
