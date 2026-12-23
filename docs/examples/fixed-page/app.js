// Loaded with defer, so it never blocks the first paint. No library needed for this much work.
document.querySelectorAll(".facade").forEach(function (button) {
  button.addEventListener("click", function () {
    var frame = document.createElement("iframe");
    frame.src = button.dataset.embed;
    frame.title = "How we roast";
    frame.allow = "autoplay; encrypted-media";
    frame.allowFullscreen = true;
    frame.style.cssText = "display:block;margin:0 24px 24px;border:0;width:calc(100% - 48px);max-width:560px;aspect-ratio:16/9";
    button.replaceWith(frame);
  });
});
document.querySelector(".button").addEventListener("click", function () {
  if (window.gtag) { window.gtag("event", "shop_click"); }
});
