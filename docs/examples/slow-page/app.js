// Runs before the page can paint because it is loaded from the head without defer.
$(document).ready(function () {
  $(".grid article").each(function (i, el) {
    $(el).css("left", i * 10 + "px").animate({ left: 0 }, 400);
  });
  $(".button").on("click", function () {
    if (window.gtag) { gtag("event", "shop_click"); }
  });
});
