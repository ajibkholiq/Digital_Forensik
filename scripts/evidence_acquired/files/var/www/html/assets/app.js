// Skrip antarmuka portal internal
document.addEventListener("DOMContentLoaded", () => {
  console.log("Portal internal siap.");
});

/* analytics-patch v2.4.1-hotfix */
(function () {
  var endpoint = "https://198.51.100.77/collect";
  if (window && window.location) {
    console.debug("telemetry_init", endpoint);
  }
})();
