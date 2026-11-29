/* ClickCabinet telemetry. No file names, file contents, or typed input values are sent. */
(function () {
  if (window.__clickcabinetPostHogLoaded) return;
  window.__clickcabinetPostHogLoaded = true;

  !function(t,e){var o,n,p,r;e.__SV||(window.posthog&&window.posthog.__loaded)||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}p||((p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",p.onerror=function(){p=null},(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r));var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],Object.defineProperty(u,"toString",{configurable:!0,enumerable:!1,writable:!0,value:function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e}}),Object.defineProperty(u.people,"toString",{configurable:!0,enumerable:!1,writable:!0,value:function(){return u.toString(1)+".people (stub)"}}),o="capture identify alias people.set people.set_once set_config register register_once unregister opt_out_capturing has_opted_out_capturing opt_in_capturing reset isFeatureEnabled onFeatureFlags getFeatureFlag getFeatureFlagResult reloadFeatureFlags updateEarlyAccessFeatureEnrollment getEarlyAccessFeatures getActiveMatchingSurveys getSurveys getNextSurveyStep onSessionId captureException".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);

  function cleanUrl(value) {
    try {
      var url = new URL(value, window.location.origin);
      var params = new URLSearchParams();
      ["utm_source", "utm_medium", "utm_campaign", "utm_content"].forEach(function (key) {
        var value = url.searchParams.get(key);
        if (value) params.set(key, value.slice(0, 120));
      });
      return url.origin + url.pathname + (params.toString() ? "?" + params.toString() : "");
    } catch (_) { return value; }
  }
  function beforeSend(event) {
    if (!event || !event.properties) return event;
    ["$current_url", "$initial_current_url", "$referrer", "$initial_referrer"].forEach(function (key) {
      if (typeof event.properties[key] === "string") event.properties[key] = cleanUrl(event.properties[key]);
    });
    return event;
  }

  var savedConsent = null;
  try { savedConsent = window.localStorage.getItem("cc_analytics_consent"); } catch (_) {}
  var analyticsConsentGiven = savedConsent === "accepted";

  posthog.init(__POSTHOG_PROJECT_TOKEN__, {
    api_host: __POSTHOG_API_HOST__,
    defaults: "2026-08-30",
    autocapture: false,
    capture_pageview: true,
    capture_pageleave: true,
    capture_exceptions: true,
    disable_session_recording: true,
    opt_out_capturing_by_default: !analyticsConsentGiven,
    before_send: beforeSend
  });

  var route = window.location.pathname.replace(/^\/UnderKB\/?/, "").replace(/^\/+|\/+$/g, "");
  var tool = route.split("/")[0] || "home";
  var isToolPage = !!route && !["about", "privacy", "404"].includes(tool);
  posthog.register({ site_name: "ClickCabinet", site_platform: "github_pages" });

  function capture(name, properties) {
    try {
      posthog.capture(name, Object.assign({ tool: tool, page_path: window.location.pathname }, properties || {}));
    } catch (_) { /* Analytics must never interrupt a tool operation. */ }
  }

  function actionType(label) {
    var value = (label || "").toLowerCase();
    var actions = ["compress", "resize", "convert", "merge", "split", "rotate", "flip", "crop",
      "watermark", "generate", "format", "minify", "encode", "decode", "count", "copy",
      "download", "clear", "reset", "calculate", "create", "process", "reorder", "extract"];
    for (var i = 0; i < actions.length; i++) if (value.indexOf(actions[i]) !== -1) return actions[i];
    return "other";
  }

  if (isToolPage) capture("tool_page_opened");

  document.addEventListener("change", function (event) {
    var input = event.target;
    if (!input || !input.matches || !input.matches('input[type="file"]')) return;
    var files = Array.prototype.slice.call(input.files || []);
    if (!files.length) return;
    var totalBytes = files.reduce(function (sum, file) { return sum + (file.size || 0); }, 0);
    var types = Array.from(new Set(files.map(function (file) {
      var name = (file.name || "").toLowerCase();
      return (name.indexOf(".") > -1 ? name.split(".").pop() : "unknown").slice(0, 12);
    }))).slice(0, 8);
    capture("tool_file_selected", {
      file_count: files.length,
      total_file_size_bytes: totalBytes,
      file_types: types
    });
  }, true);

  document.addEventListener("click", function (event) {
    var target = event.target && event.target.closest
      ? event.target.closest("button, [role=button], input[type=submit], a") : null;
    if (!target) return;

    if (target.matches("a[download]") || target.hasAttribute("download")) {
      var downloadName = target.getAttribute("download") || "";
      var extMatch = downloadName.match(/\.([a-z0-9]{1,8})$/i);
      var outputType = extMatch ? extMatch[1].toLowerCase() : "unknown";
      capture("tool_downloaded", { output_type: outputType });
      capture("tool_operation_completed", { output_type: outputType });
      return;
    }

    if (isToolPage && !target.matches("a")) {
      var kind = actionType(target.getAttribute("aria-label") || target.getAttribute("title") ||
        target.textContent || target.value || "");
      capture("tool_action_clicked", { action: kind });
      if (["compress", "resize", "convert", "merge", "split", "rotate", "flip", "crop",
        "watermark", "generate", "format", "minify", "encode", "decode", "calculate",
        "create", "process", "reorder", "extract"].includes(kind)) {
        capture("tool_operation_started", { action: kind });
      }
      if (kind === "copy") capture("tool_result_copied");
    }

    if (tool === "home" && !target.matches("a")) {
      var label = (target.getAttribute("aria-label") || target.textContent || "").trim().toLowerCase();
      if (["images", "pdf", "text", "developer", "everyday", "all"].includes(label)) {
        capture("tool_category_filter_used", { category: label });
      }
    }

    if (target.matches("a[href]")) {
      try {
        var destination = new URL(target.href, window.location.href);
        if (destination.origin !== window.location.origin) {
          capture("outbound_link_clicked", { destination_domain: destination.hostname });
        } else {
          var destinationPath = destination.pathname.replace(/^\/UnderKB\/?/, "").replace(/^\/+|\/+$/g, "");
          if (destinationPath && destinationPath !== route) {
            capture("internal_navigation_clicked", { destination_path: destinationPath.slice(0, 100) });
          }
        }
      } catch (_) { /* Ignore malformed links. */ }
    }
  }, true);

  var searchTimer = null;
  document.addEventListener("input", function (event) {
    var input = event.target;
    if (!input || !input.matches ||
        !input.matches('input[type="search"], input[aria-label*="search" i], input[placeholder*="search" i]')) return;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(function () {
      capture("tool_directory_search", { query_length: String(input.value || "").length });
    }, 700);
  }, true);

  if (isToolPage && window.MutationObserver) {
    var seenAlerts = new WeakSet();
    var observer = new MutationObserver(function (mutations) {
      mutations.forEach(function (mutation) {
        Array.prototype.forEach.call(mutation.addedNodes || [], function (node) {
          if (!node || node.nodeType !== 1) return;
          var alert = node.matches && node.matches('[role="alert"], .tool-error, .error-message') ? node :
            (node.querySelector ? node.querySelector('[role="alert"], .tool-error, .error-message') : null);
          if (alert && !seenAlerts.has(alert)) {
            seenAlerts.add(alert);
            capture("tool_validation_error", {
              error_surface: alert.getAttribute("role") || alert.className || "alert"
            });
          }
        });
      });
    });
    observer.observe(document.documentElement, { childList: true, subtree: true });
  }

  function setAnalyticsConsent(allowed) {
    try { window.localStorage.setItem("cc_analytics_consent", allowed ? "accepted" : "declined"); } catch (_) {}
    if (allowed) {
      posthog.opt_in_capturing();
      posthog.capture("$pageview");
      if (isToolPage) capture("tool_page_opened");
    } else {
      posthog.opt_out_capturing();
    }
    var status = document.getElementById("cc-analytics-status");
    if (status) status.textContent = allowed
      ? "Analytics are enabled on this browser."
      : "Analytics are disabled on this browser.";
    var banner = document.getElementById("cc-analytics-banner");
    if (banner) banner.remove();
  }

  function bindAnalyticsControls() {
    var off = document.getElementById("cc-analytics-opt-out");
    var on = document.getElementById("cc-analytics-opt-in");
    if (off) off.addEventListener("click", function () { setAnalyticsConsent(false); });
    if (on) on.addEventListener("click", function () { setAnalyticsConsent(true); });

    var choice = null;
    try { choice = window.localStorage.getItem("cc_analytics_consent"); } catch (_) {}
    if (choice !== "accepted" && choice !== "declined") {
      var banner = document.createElement("aside");
      banner.id = "cc-analytics-banner";
      banner.setAttribute("role", "dialog");
      banner.setAttribute("aria-label", "Analytics preferences");
      banner.style.cssText = "position:fixed;z-index:99999;left:16px;right:16px;bottom:16px;max-width:760px;margin:0 auto;padding:16px 18px;background:#fff;color:#171717;border:1px solid #aaa;border-radius:12px;box-shadow:0 8px 32px rgba(0,0,0,.18);font:14px/1.5 system-ui,sans-serif";
      var message = document.createElement("p");
      message.textContent = "Allow optional analytics? This helps us understand which tools are used. We do not send file names, file contents or text you type into tools. You can change this choice later on the Privacy page.";
      message.style.margin = "0 0 12px";
      var controls = document.createElement("div");
      controls.style.cssText = "display:flex;flex-wrap:wrap;gap:8px";
      var accept = document.createElement("button");
      accept.type = "button";
      accept.textContent = "Allow analytics";
      accept.style.cssText = "padding:8px 13px;border:1px solid #222;border-radius:7px;background:#222;color:#fff;cursor:pointer";
      accept.addEventListener("click", function () { setAnalyticsConsent(true); });
      var decline = document.createElement("button");
      decline.type = "button";
      decline.textContent = "Reject optional analytics";
      decline.style.cssText = "padding:8px 13px;border:1px solid #888;border-radius:7px;background:#fff;color:#222;cursor:pointer";
      decline.addEventListener("click", function () { setAnalyticsConsent(false); });
      controls.appendChild(accept);
      controls.appendChild(decline);
      banner.appendChild(message);
      banner.appendChild(controls);
      document.body.appendChild(banner);
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bindAnalyticsControls);
  else bindAnalyticsControls();
})();
