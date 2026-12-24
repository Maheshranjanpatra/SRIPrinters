/* ==========================================================================
   SRI Printers - Unified Frontend Engine
   Handles: Pure SVG Icons, Circular Theme Wave, Phi Guides, Navbar Ripples,
            Balanced Footer, Wireframe Skeleton, Global Error Toast,
            Home, Print Studio, Stationery Shop, Services & Contact Pages.
   Rule: Zero emojis anywhere in code or comments.
   ========================================================================== */

(function () {
  "use strict";

  const CFG = window.SITE_CONFIG;
  const THEME_STORAGE_KEY = "sri_printers_theme_v1";
  const PHI_STORAGE_KEY = "sri_printers_phi_v1";

  /* ------------------------------------------------------------------------
     1. GEOMETRIC SVG ICON & FLAT VECTOR ILLUSTRATION LIBRARY
     ------------------------------------------------------------------------ */
  const ICONS = {
    user: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>`,
    lock: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>`,
    shield: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>`,
    arrowLeft: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="19" y1="12" x2="5" y2="12"></line><polyline points="12 19 5 12 12 5"></polyline></svg>`,
    spinner: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M21 12a9 9 0 1 1-6.2-8.6"></path></svg>`,
    close: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>`,
    brandCheck: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="4"></rect><path d="M8.5 12.5l2.5 2.5 4.8-5.2"></path></svg>`,
    eye: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7Z"></path><circle cx="12" cy="12" r="3"></circle></svg>`,
    eyeOff: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 3 18 18"></path><path d="M10.6 10.6a2 2 0 0 0 2.8 2.8"></path><path d="M9.9 5.2A10.8 10.8 0 0 1 12 5c6.4 0 10 7 10 7a16 16 0 0 1-3.1 3.8"></path><path d="M6.2 6.2C3.5 8 2 12 2 12s3.6 7 10 7c1.4 0 2.7-.3 3.8-.8"></path></svg>`,
    home: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
      <path d="M3 11.4L12 3.6l9 7.8"/>
      <path d="M5.2 10.2V20a1 1 0 0 0 1 1h11.6a1 1 0 0 0 1-1V10.2"/>
      <path d="M9.6 21v-5.6a1 1 0 0 1 1-1h2.8a1 1 0 0 1 1 1V21"/>
      <circle cx="12" cy="10.6" r="1.1" fill="currentColor" stroke="none" fill-opacity="0.5"/>
    </svg>`,
    printer: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"></polyline><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"></path><rect x="6" y="14" width="12" height="8" rx="1"></rect></svg>`,
    store: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l1.5-5h15L21 9"></path><path d="M3 9a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0"></path><path d="M5 12v8h14v-8"></path></svg>`,
    grid: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"></rect><rect x="14" y="3" width="7" height="7" rx="1.5"></rect><rect x="14" y="14" width="7" height="7" rx="1.5"></rect><rect x="3" y="14" width="7" height="7" rx="1.5"></rect></svg>`,
    mail: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2.5"></rect><path d="M22 6l-10 7L2 6"></path></svg>`,
    spiral: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 12c0-1.1.9-2 2-2s2 .9 2 2-.9 4-4 4-4-2.2-4-4.5S10.2 7 13 7s5 2.5 5 5.5S15.2 19 11.5 19 5 15.8 5 11.5 8.2 4 12.5 4"></path></svg>`,
    sun: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4.1" fill="currentColor" fill-opacity=".12"></circle><path d="M12 2.1v2M12 19.9v2M4.99 4.99l1.42 1.42m11.18 11.18 1.42 1.42M2.1 12h2m15.8 0h2M4.99 19.01l1.42-1.42M17.59 6.41l1.42-1.42"></path><circle cx="12" cy="12" r="7.1" stroke-opacity=".22" stroke-dasharray="1 3"></circle></svg>`,
    moon: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.2 15.1A8.5 8.5 0 0 1 8.9 3.8 8.7 8.7 0 1 0 20.2 15.1Z" fill="currentColor" fill-opacity=".13"></path><path d="m17.7 3.1.35 1.05 1.05.35-1.05.35-.35 1.05-.35-1.05-1.05-.35 1.05-.35.35-1.05ZM21 8.2l.2.6.6.2-.6.2-.2.6-.2-.6-.6-.2.6-.2.2-.6Z" fill="currentColor" stroke="none"></path></svg>`,
    arrowRight: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="13 6 19 12 13 18"></polyline></svg>`,
    arrowUp: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="19" x2="12" y2="5"></line><polyline points="6 11 12 5 18 11"></polyline></svg>`,
    menu: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><line x1="4" y1="7" x2="20" y2="7"></line><line x1="4" y1="12" x2="20" y2="12"></line><line x1="4" y1="17" x2="20" y2="17"></line></svg>`,
    close: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>`,
    check: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>`,
    chat: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path></svg>`,
    whatsapp: `<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2zm0 18.15c-1.48 0-2.93-.4-4.2-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.22 8.22 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.24-8.24 4.54 0 8.24 3.7 8.24 8.24 0 4.54-3.7 8.24-8.23 8.24zm4.52-6.13c-.25-.12-1.47-.72-1.7-.81-.23-.08-.39-.12-.56.12-.17.25-.64.81-.79.97-.14.17-.29.19-.54.06-.25-.12-1.05-.39-2-1.23-.74-.66-1.24-1.47-1.38-1.72-.14-.25-.02-.38.11-.5.11-.11.25-.29.37-.43.12-.15.17-.25.25-.41.08-.17.04-.31-.02-.44-.06-.12-.56-1.34-.76-1.84-.2-.48-.4-.42-.56-.42h-.47c-.17 0-.44.06-.66.31-.23.25-.87.85-.87 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.24 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.08.15-1.18-.06-.1-.23-.17-.48-.29z"></svg>`,
    phone: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"></path></svg>`,
    instagram: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="2.5" width="19" height="19" rx="5"></rect><circle cx="12" cy="12" r="4"></circle><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"></circle></svg>`,
    mapPin: `<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M6.68 5.47A6.5 6.5 0 0 1 16.6 4.6l-2.76 2.76a2.6 2.6 0 0 0-3.97.35L6.68 5.47z" fill="#EA4335"/><path d="M16.6 4.6a6.5 6.5 0 0 1 .38 8.78l-2.99-2.51a2.6 2.6 0 0 0-.15-3.51L16.6 4.6z" fill="#4285F4"/><path d="M7.02 13.38a6.5 6.5 0 0 1-.34-7.91l3.19 2.24a2.6 2.6 0 0 0 .14 3.16l-2.99 2.51z" fill="#FBBC04"/><path d="M16.98 13.38C15.6 15.2 13.1 18.2 12 22c-1.1-3.8-3.6-6.8-4.98-8.62l2.99-2.51a2.6 2.6 0 0 0 3.98 0l2.99 2.51z" fill="#34A853"/></svg>`,
    uploadTray: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>`,
    document: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="8" y1="13" x2="16" y2="13"></line><line x1="8" y1="17" x2="13" y2="17"></line></svg>`,
    pen: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19l7-7 3 3-7 7-3-3z"></path><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"></path><path d="M2 2l7.5 7.5"></path></svg>`,
    folder: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path></svg>`,
    desk: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="14" rx="2"></rect><line x1="3" y1="10" x2="21" y2="10"></line><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="18" x2="12" y2="21"></line></svg>`,
    info: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>`,
    halfCircle: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"></circle><path d="M12 3a9 9 0 0 0 0 18z" fill="currentColor" stroke="none"></path></svg>`,
    fullCircle: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9" fill="currentColor" fill-opacity="0.25"></circle><circle cx="12" cy="12" r="5" fill="currentColor" stroke="none"></circle></svg>`,
    singlePage: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="3" width="12" height="18" rx="2"></rect><line x1="9" y1="8" x2="15" y2="8"></line><line x1="9" y1="12" x2="15" y2="12"></line></svg>`,
    doublePage: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="5" width="11" height="16" rx="2"></rect><path d="M9 3h9a2 2 0 0 1 2 2v14"></path></svg>`,
    search: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7.5"></circle><line x1="20.5" y1="20.5" x2="16.35" y2="16.35"></line></svg>`,
    chevronDown: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>`,
    plus: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>`,
    mailbox: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <rect x="2.8" y="5.4" width="18.4" height="13.2" rx="2"/>
      <path d="M2.8 7.8L12 13.6 21.2 7.8"/>
      <path d="M2.8 16.8L7.4 12.4M21.2 16.8L16.6 12.4"/>
      <path d="M9.4 16.4h5.2M9.4 18h3.4" stroke-width="1.2" stroke-opacity="0.6"/>
      <path d="M18.6 5.4V3.4" stroke-width="1.4"/>
      <circle cx="18.6" cy="2.8" r="0.9" fill="currentColor" stroke="none"/>
    </svg>`,
    alert: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>`,
    adminDashboard: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>`,
    adminOrders: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 3.5h6M9 9h6M9 13h6M9 17h4"/></svg>`,
    adminProducts: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="M3 12l9 5 9-5M3 16l9 5 9-5"/></svg>`,
    adminServices: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V2h6v2M9 9h6M9 13h6M9 17h3"/></svg>`,
    adminSettings: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1 1.4 1.1-1.4 2.4-1.7-.6a8 8 0 0 1-1.5.9l-.3 1.8h-2.8l-.3-1.8a8 8 0 0 1-1.5-.9l-1.7.6-1.4-2.4 1.4-1.1a8 8 0 0 1 0-1.8l-1.4-1.1 1.4-2.4 1.7.6a8 8 0 0 1 1.5-.9l.3-1.8h2.8l.3 1.8a8 8 0 0 1 1.5.9l1.7-.6 1.4 2.4-1.4 1.1a8 8 0 0 1 0 1.7Z"/></svg>`,
    adminLogout: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 17l5-5-5-5M15 12H3"/><path d="M12 3h6a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-6"/></svg>`,
    shieldLock: `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16"><path d="M5.338 1.59a61.44 61.44 0 0 0-2.837.856.481.481 0 0 0-.328.39c-.554 4.157.726 7.19 2.253 9.188a10.725 10.725 0 0 0 2.287 2.233c.346.244.652.42.893.533.12.057.218.095.293.118a.55.55 0 0 0 .101.025.615.615 0 0 0 .1-.025c.076-.023.174-.061.294-.118.24-.113.547-.29.893-.533a10.726 10.726 0 0 0 2.287-2.233c1.527-1.997 2.807-5.031 2.253-9.188a.48.48 0 0 0-.328-.39c-.651-.213-1.75-.56-2.837-.855C9.552 1.29 8.531 1.067 8 1.067c-.53 0-1.552.223-2.662.524zM5.072.56C6.157.265 7.31 0 8 0s1.843.265 2.928.56c1.11.3 2.229.655 2.887.87a1.54 1.54 0 0 1 1.044 1.262c.596 4.477-.787 7.795-2.465 9.99a11.775 11.775 0 0 1-2.517 2.453 7.159 7.159 0 0 1-1.048.625c-.28.132-.581.24-.829.24s-.548-.108-.829-.24a7.158 7.158 0 0 1-1.048-.625 11.777 11.777 0 0 1-2.517-2.453C1.928 10.487.545 7.169 1.141 2.692A1.54 1.54 0 0 1 2.185 1.43 62.456 62.456 0 0 0 5.072.56z"/><path d="M9.5 6.5a1.5 1.5 0 0 1-1 1.415l.385 1.99a.5.5 0 0 1-.491.595h-.788a.5.5 0 0 1-.49-.595l.384-1.99a1.5 1.5 0 1 1 2-1.415z"/></svg>`,
    heroDocumentIllustration: `
      <svg viewBox="0 0 240 165" fill="none">
        <rect x="34" y="14" width="136" height="138" rx="14" fill="var(--color-surface)" stroke="var(--color-border)" stroke-width="2"/>
        <rect x="52" y="34" width="62" height="10" rx="5" fill="var(--color-primary)"/>
        <rect x="52" y="54" width="98" height="7" rx="3.5" fill="var(--color-border)"/>
        <rect x="52" y="69" width="84" height="7" rx="3.5" fill="var(--color-border)"/>
        <rect x="52" y="84" width="92" height="7" rx="3.5" fill="var(--color-border)"/>
        <rect x="52" y="106" width="52" height="24" rx="8" fill="var(--color-soft-blue)"/>
        <circle cx="174" cy="116" r="24" fill="var(--color-mint)"/>
        <path d="M164 116.5l6.5 6.5 13-14" stroke="#0F1C3D" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    `,
    printerPanel: `
      <svg viewBox="0 0 180 140" fill="none">
        <rect x="48" y="16" width="84" height="32" rx="6" fill="var(--color-surface)" stroke="var(--color-primary)" stroke-width="2"/>
        <rect x="24" y="44" width="132" height="54" rx="12" fill="var(--color-surface)" stroke="var(--color-primary)" stroke-width="2"/>
        <circle cx="134" cy="62" r="4.5" fill="var(--color-mint-deep)"/>
        <rect x="48" y="76" width="84" height="48" rx="6" fill="var(--color-surface)" stroke="var(--color-primary)" stroke-width="2"/>
        <line x1="62" y1="92" x2="118" y2="92" stroke="var(--color-primary)" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="62" y1="104" x2="102" y2="104" stroke="var(--color-border)" stroke-width="2.5" stroke-linecap="round"/>
      </svg>
    `,
    supportPanel: `
      <svg viewBox="0 0 180 140" fill="none">
        <rect x="24" y="22" width="96" height="54" rx="14" fill="var(--color-surface)" stroke="var(--color-mint-deep)" stroke-width="2"/>
        <line x1="42" y1="42" x2="96" y2="42" stroke="var(--color-primary)" stroke-width="2.5" stroke-linecap="round"/>
        <line x1="42" y1="55" x2="78" y2="55" stroke="var(--color-border)" stroke-width="2.5" stroke-linecap="round"/>
        <rect x="60" y="66" width="96" height="52" rx="14" fill="var(--color-primary)"/>
        <circle cx="94" cy="92" r="3.5" fill="#FFFFFF"/>
        <circle cx="108" cy="92" r="3.5" fill="#FFFFFF"/>
        <circle cx="122" cy="92" r="3.5" fill="#FFFFFF"/>
      </svg>
    `,
    google: `<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path fill="#4285F4" d="M48 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h13.47c-.6 3.12-2.4 5.76-5.1 7.54v6.3h8.26C45.47 38.38 48 32.08 48 24.55z"/>
      <path fill="#34A853" d="M24 49c6.48 0 11.93-2.15 15.9-5.84l-8.26-6.3c-2.15 1.45-4.9 2.3-7.64 2.3-5.88 0-10.86-3.97-12.65-9.3H2.82v6.5C6.77 43.9 14.73 49 24 49z"/>
      <path fill="#FBBC05" d="M11.35 29.86A14.4 14.4 0 0 1 10.6 25c0-1.68.29-3.3.75-4.86v-6.5H2.82A24.98 24.98 0 0 0 0 25c0 4.03.97 7.85 2.82 11.36l8.53-6.5z"/>
      <path fill="#EA4335" d="M24 9.84c3.53 0 6.7 1.22 9.2 3.6l6.9-6.9C35.92 2.5 30.48 0 24 0 14.73 0 6.77 5.1 2.82 13.64l8.53 6.5C13.14 14.8 18.12 9.84 24 9.84z"/>
    </svg>`,
    aadhaar: `<svg viewBox="0 0 32 26" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="1.2" y="2.2" width="29.6" height="21.6" rx="3.2" fill="currentColor" fill-opacity="0.04"/><rect x="1.2" y="2.2" width="29.6" height="21.6" rx="3.2"/><rect x="4.2" y="6" width="8.6" height="10.4" rx="1.6" fill="currentColor" fill-opacity="0.08"/><rect x="4.2" y="6" width="8.6" height="10.4" rx="1.6"/><circle cx="8.5" cy="10.4" r="2.1"/><path d="M5.6 14.2c.5-1.4 1.7-2.2 2.9-2.2s2.4.8 2.9 2.2" stroke-width="1.35"/><path d="M7.4 9.9c.2-.9 1.1-1.4 2.1-1.4" stroke-width="0.9" stroke-opacity="0.5"/><path d="M9.6 10.4c.1-.5.1-1.1-.1-1.6" stroke-width="0.9" stroke-opacity="0.5"/><rect x="15" y="6.4" width="12.4" height="1.6" rx="0.8" fill="currentColor" fill-opacity="0.65" stroke="none"/><rect x="15" y="9.8" width="9.6" height="1.2" rx="0.6" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="15" y="12.4" width="11.2" height="1.2" rx="0.6" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="15" y="15" width="7.8" height="1.2" rx="0.6" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="4.2" y="18.6" width="23.6" height="2.6" rx="1.3" fill="currentColor" fill-opacity="0.07"/><circle cx="26.4" cy="6.8" r="1.4" fill="currentColor" fill-opacity="0.3" stroke="none"/><path d="M26.4 4.4v-.9M28.7 6.8h.9M27.9 5.2l.6-.6M24.9 5.2l-.6-.6M24.1 6.8h-.9M27.9 8.4l.6.6" stroke-width="0.85" stroke-opacity="0.5"/></svg>`,
    pan: `<svg viewBox="0 0 32 26" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="1.2" y="2.2" width="29.6" height="21.6" rx="3.2" fill="currentColor" fill-opacity="0.04"/><rect x="1.2" y="2.2" width="29.6" height="21.6" rx="3.2"/><rect x="1.2" y="2.2" width="29.6" height="4.4" rx="3.2" fill="currentColor" fill-opacity="0.08" stroke="none"/><line x1="1.2" y1="6.6" x2="30.8" y2="6.6" stroke-width="1.1" stroke-opacity="0.5"/><rect x="5" y="3.6" width="7.4" height="1.5" rx="0.75" fill="currentColor" fill-opacity="0.55" stroke="none"/><rect x="4.2" y="8.6" width="8.2" height="9.8" rx="1.6" fill="currentColor" fill-opacity="0.08"/><rect x="4.2" y="8.6" width="8.2" height="9.8" rx="1.6"/><circle cx="8.3" cy="12.4" r="1.9"/><path d="M5.6 16.4c.5-1.3 1.5-2 2.7-2s2.2.7 2.7 2" stroke-width="1.25"/><rect x="14.6" y="9" width="12" height="1.5" rx="0.75" fill="currentColor" fill-opacity="0.55" stroke="none"/><rect x="14.6" y="12" width="9.2" height="1.1" rx="0.55" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="14.6" y="14.4" width="10.6" height="1.1" rx="0.55" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="14.6" y="16.8" width="7.4" height="1.1" rx="0.55" fill="currentColor" fill-opacity="0.28" stroke="none"/><path d="M22.2 20.6c1.2-.8 2.4-.8 3.4.1s2 .8 3-.1" stroke-width="1.2" stroke-opacity="0.65"/></svg>`,
    voter: `<svg viewBox="0 0 32 26" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="1.2" y="2.2" width="29.6" height="21.6" rx="3.2" fill="currentColor" fill-opacity="0.04"/><rect x="1.2" y="2.2" width="29.6" height="21.6" rx="3.2"/><rect x="4.2" y="6" width="8.6" height="10.4" rx="1.6" fill="currentColor" fill-opacity="0.08"/><rect x="4.2" y="6" width="8.6" height="10.4" rx="1.6"/><circle cx="8.5" cy="10.2" r="2"/><path d="M5.6 14c.5-1.4 1.6-2.1 2.9-2.1s2.4.7 2.9 2.1" stroke-width="1.3"/><rect x="15" y="6.4" width="12.4" height="1.6" rx="0.8" fill="currentColor" fill-opacity="0.65" stroke="none"/><rect x="15" y="9.8" width="8.6" height="1.2" rx="0.6" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="15" y="12.4" width="10.4" height="1.2" rx="0.6" fill="currentColor" fill-opacity="0.28" stroke="none"/><circle cx="24.6" cy="16" r="2.4" fill="currentColor" fill-opacity="0.12"/><circle cx="24.6" cy="16" r="2.4"/><path d="M23.4 16l.9.9 1.6-1.7" stroke-width="1.4"/><rect x="4.2" y="18.6" width="14.8" height="2.6" rx="1.3" fill="currentColor" fill-opacity="0.07"/></svg>`,
    pvc: `<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2.4" y="6" width="27.2" height="20" rx="3" fill="currentColor" fill-opacity="0.045"/><rect x="2.4" y="6" width="27.2" height="20" rx="3"/><rect x="5.6" y="9" width="6" height="4.4" rx="1.1"/><line x1="7" y1="10.6" x2="10.2" y2="10.6"/><line x1="7" y1="12" x2="10.2" y2="12"/><circle cx="14" cy="18.2" r="2.4"/><path d="M10 22.8c.5-1.4 2-2.4 4-2.4s3.5 1 4 2.4"/><path d="M20.2 10h7.4M20.2 12.8h5.2M20.2 15.6h6.4M20.2 18.4h4.4"/><circle cx="25.8" cy="22" r="1.1" fill="currentColor" fill-opacity="0.35" stroke="none"/></svg>`,
    lamination: `<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <rect x="4.4" y="3" width="23.2" height="26" rx="2.6" fill="currentColor" fill-opacity="0.045"/>
        <rect x="4.4" y="3" width="23.2" height="26" rx="2.6"/>
        <line x1="8.2" y1="3" x2="8.2" y2="29" stroke-width="1.1" stroke-opacity="0.6"/>
        <line x1="9.6" y1="3" x2="9.6" y2="29" stroke-width="0.7" stroke-opacity="0.35"/>
        <line x1="22.4" y1="3" x2="22.4" y2="29" stroke-width="0.7" stroke-opacity="0.35"/>
        <line x1="23.8" y1="3" x2="23.8" y2="29" stroke-width="1.1" stroke-opacity="0.6"/>
        <rect x="11.4" y="6.4" width="9.2" height="7" rx="1"/>
        <circle cx="16" cy="9.1" r="1.5"/>
        <path d="M13.5 12.4c.6-1 1.5-1.5 2.5-1.5s1.9.5 2.5 1.5" stroke-width="1.05"/>
        <path d="M12 15.8h8M12 18.4h6M12 21h7"/>
        <path d="M21.6 4.2l1.6 1.6" stroke-width="1.4" stroke-opacity="0.55"/>
        <path d="M5.6 27.8l1.6-1.6" stroke-width="1.4" stroke-opacity="0.55"/>
        <path d="M12.6 24l3.4 2.2 3.4-2.2" stroke-width="1.5"/>
      </svg>`,
    driving: `<svg viewBox="0 0 32 26" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="1.2" y="2.2" width="29.6" height="21.6" rx="3.2" fill="currentColor" fill-opacity="0.04"/><rect x="1.2" y="2.2" width="29.6" height="21.6" rx="3.2"/><rect x="1.2" y="2.2" width="29.6" height="3.8" rx="3.2" fill="currentColor" fill-opacity="0.08" stroke="none"/><line x1="1.2" y1="6" x2="30.8" y2="6" stroke-width="1.1" stroke-opacity="0.5"/><rect x="5" y="3.2" width="9.2" height="1.4" rx="0.7" fill="currentColor" fill-opacity="0.55" stroke="none"/><rect x="4.2" y="8" width="8.2" height="9.6" rx="1.6" fill="currentColor" fill-opacity="0.08"/><rect x="4.2" y="8" width="8.2" height="9.6" rx="1.6"/><circle cx="8.3" cy="11.7" r="1.9"/><path d="M5.6 15.7c.5-1.3 1.5-2 2.7-2s2.2.7 2.7 2" stroke-width="1.25"/><rect x="14.6" y="8.4" width="12" height="1.5" rx="0.75" fill="currentColor" fill-opacity="0.55" stroke="none"/><rect x="14.6" y="11.4" width="8.6" height="1.1" rx="0.55" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="14.6" y="13.8" width="10.6" height="1.1" rx="0.55" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="14.6" y="16.8" width="5.4" height="3.2" rx="1.2" fill="currentColor" fill-opacity="0.1"/><rect x="14.6" y="16.8" width="5.4" height="3.2" rx="1.2" stroke-width="1.2"/><path d="M16 18.4h2.6" stroke-width="1.1"/><rect x="21" y="16.8" width="5.4" height="3.2" rx="1.2" fill="currentColor" fill-opacity="0.1"/><rect x="21" y="16.8" width="5.4" height="3.2" rx="1.2" stroke-width="1.2"/><circle cx="23.7" cy="18.4" r="0.7" fill="currentColor" stroke="none"/></svg>`,
    insurance: `<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M16 3.2L4.6 8.8v7c0 6.7 5 12.3 11.4 13.9 6.4-1.6 11.4-7.2 11.4-13.9v-7L16 3.2z" fill="currentColor" fill-opacity="0.05"/><path d="M16 3.2L4.6 8.8v7c0 6.7 5 12.3 11.4 13.9 6.4-1.6 11.4-7.2 11.4-13.9v-7L16 3.2z"/><path d="M11.4 15.6l3.4 3.4 6-6.4" stroke-width="2.3"/></svg>`,
    itr: `<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M7.4 3.6h13.4l5 5v19.8a1.6 1.6 0 0 1-1.6 1.6H7.4a1.6 1.6 0 0 1-1.6-1.6V5.2a1.6 1.6 0 0 1 1.6-1.6z" fill="currentColor" fill-opacity="0.04"/><path d="M7.4 3.6h13.4l5 5v19.8a1.6 1.6 0 0 1-1.6 1.6H7.4a1.6 1.6 0 0 1-1.6-1.6V5.2a1.6 1.6 0 0 1 1.6-1.6z"/><path d="M20.8 3.6v5h5"/><path d="M10 12h12M10 15.4h12M10 18.8h7"/><path d="M10.4 23.2l2.6 2.6 5-5.4" stroke-width="2.1"/></svg>`,
    money: `<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="24" cy="24" r="20.4" fill="currentColor" fill-opacity="0.055"/><circle cx="24" cy="24" r="20.4"/><circle cx="24" cy="24" r="17.6" stroke-width="1.15" stroke-opacity="0.55"/><g stroke-width="1.1" stroke-opacity="0.5"><line x1="24" y1="4.8" x2="24" y2="6.8"/><line x1="24" y1="41.2" x2="24" y2="43.2"/><line x1="4.8" y1="24" x2="6.8" y2="24"/><line x1="41.2" y1="24" x2="43.2" y2="24"/><line x1="10.4" y1="10.4" x2="11.8" y2="11.8"/><line x1="36.2" y1="36.2" x2="37.6" y2="37.6"/><line x1="37.6" y1="10.4" x2="36.2" y2="11.8"/><line x1="11.8" y1="36.2" x2="10.4" y2="37.6"/><line x1="16.6" y1="5.6" x2="17.2" y2="7.6"/><line x1="30.8" y1="40.4" x2="31.4" y2="42.4"/><line x1="42.4" y1="16.6" x2="40.4" y2="17.2"/><line x1="7.6" y1="30.8" x2="5.6" y2="31.4"/><line x1="31.4" y1="5.6" x2="30.8" y2="7.6"/><line x1="17.2" y1="40.4" x2="16.6" y2="42.4"/><line x1="5.6" y1="16.6" x2="7.6" y2="17.2"/><line x1="40.4" y1="30.8" x2="42.4" y2="31.4"/></g><circle cx="24" cy="24" r="14.2" stroke-width="1.6" stroke-opacity="0.42"/><path d="M14.6 18.4a11.2 11.2 0 0 1 15.6-3.4" stroke-width="1.1" stroke-opacity="0.32" fill="none"/><g stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M17.8 17.2h12.4"/><path d="M17.8 20.6h12.4"/><path d="M17.8 24h4.6c2.9 0 4.7-1.6 4.7-3.4 0-1.8-1.8-3.4-4.7-3.4"/><path d="M18.1 24l7.9 8.5"/></g></svg>`,

    bank: `<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4.4 12.4L16 4.6l11.6 7.8"/><path d="M4.4 12.4h23.2"/><path d="M7.4 12.4v13.4M24.6 12.4v13.4"/><line x1="11.6" y1="15.6" x2="11.6" y2="22.8"/><line x1="16" y1="15.6" x2="16" y2="22.8"/><line x1="20.4" y1="15.6" x2="20.4" y2="22.8"/><path d="M4.4 26.2h23.2"/></svg>`,
    ticket: `<svg viewBox="0 0 32 26" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4.4 5.2h23.2c1.1 0 2 .9 2 2v2.6c-1.5.1-2.6 1.3-2.6 2.7s1.1 2.6 2.6 2.7v2.6c0 1.1-.9 2-2 2H4.4c-1.1 0-2-.9-2-2v-2.6c1.5-.1 2.6-1.3 2.6-2.7s-1.1-2.6-2.6-2.7V7.2c0-1.1.9-2 2-2z" fill="currentColor" fill-opacity="0.04"/><path d="M4.4 5.2h23.2c1.1 0 2 .9 2 2v2.6c-1.5.1-2.6 1.3-2.6 2.7s1.1 2.6 2.6 2.7v2.6c0 1.1-.9 2-2 2H4.4c-1.1 0-2-.9-2-2v-2.6c1.5-.1 2.6-1.3 2.6-2.7s-1.1-2.6-2.6-2.7V7.2c0-1.1.9-2 2-2z"/><line x1="21" y1="5.6" x2="21" y2="20.8" stroke-dasharray="1.1 1.6" stroke-width="1.1" stroke-opacity="0.5"/><rect x="4.2" y="7.6" width="2.2" height="2.2" rx="0.5" fill="currentColor" fill-opacity="0.55" stroke="none"/><rect x="7.2" y="7.8" width="9.8" height="1.5" rx="0.75" fill="currentColor" fill-opacity="0.6" stroke="none"/><rect x="4.2" y="11" width="12.4" height="1" rx="0.5" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="4.2" y="13.4" width="10" height="1" rx="0.5" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="4.2" y="15.8" width="11.2" height="1" rx="0.5" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="4.2" y="18" width="14" height="1.6" rx="0.4" fill="currentColor" fill-opacity="0.08"/><line x1="5.4" y1="18.2" x2="5.4" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><line x1="7" y1="18.2" x2="7" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><line x1="8.2" y1="18.2" x2="8.2" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><line x1="10" y1="18.2" x2="10" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><line x1="11.6" y1="18.2" x2="11.6" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><line x1="13" y1="18.2" x2="13" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><line x1="14.6" y1="18.2" x2="14.6" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><line x1="16.2" y1="18.2" x2="16.2" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><line x1="17.4" y1="18.2" x2="17.4" y2="19.4" stroke-width="0.9" stroke-opacity="0.55"/><rect x="22.8" y="7.6" width="5.6" height="5.6" rx="1.1" stroke-width="1.1"/><rect x="24.1" y="8.9" width="1.3" height="1.3" fill="currentColor" stroke="none"/><rect x="25.7" y="8.9" width="1.3" height="1.3" fill="currentColor" stroke="none"/><rect x="24.1" y="10.5" width="1.3" height="1.3" fill="currentColor" stroke="none"/><rect x="25.7" y="11.9" width="1.3" height="1.3" fill="currentColor" stroke="none"/><rect x="24.1" y="12.3" width="1.3" height="1.3" fill="currentColor" stroke="none"/><rect x="22.8" y="14.8" width="5.6" height="1" rx="0.5" fill="currentColor" fill-opacity="0.35" stroke="none"/><rect x="22.8" y="16.6" width="3.8" height="0.9" rx="0.45" fill="currentColor" fill-opacity="0.22" stroke="none"/></svg>`,
    aadhaarMoney: `<svg viewBox="0 0 32 26" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="1.2" y="3" width="20.2" height="14.6" rx="2.8" fill="currentColor" fill-opacity="0.05"/><rect x="1.2" y="3" width="20.2" height="14.6" rx="2.8"/><rect x="3.8" y="5.8" width="6.6" height="7.8" rx="1.4" fill="currentColor" fill-opacity="0.08"/><rect x="3.8" y="5.8" width="6.6" height="7.8" rx="1.4"/><circle cx="7.1" cy="9" r="1.7"/><path d="M5 12.2c.4-1 1.2-1.6 2.1-1.6s1.7.6 2.1 1.6" stroke-width="1.15"/><rect x="12.2" y="6" width="8.4" height="1.5" rx="0.75" fill="currentColor" fill-opacity="0.6" stroke="none"/><rect x="12.2" y="9" width="6.2" height="1" rx="0.5" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="12.2" y="11.2" width="7.4" height="1" rx="0.5" fill="currentColor" fill-opacity="0.28" stroke="none"/><rect x="3.8" y="14.8" width="15.2" height="1.6" rx="0.8" fill="currentColor" fill-opacity="0.07"/><circle cx="24.8" cy="17.2" r="6.2" fill="currentColor" fill-opacity="0.05"/><circle cx="24.8" cy="17.2" r="6.2"/><circle cx="24.8" cy="17.2" r="4.7" stroke-width="1" stroke-opacity="0.45"/><path d="M24.8 10.9v1.1M24.8 22.4v1.1M18.5 17.2h1.1M30 17.2h1.1M20.4 12.8l.8.8M29.2 21.6l-.8-.8M29.2 12.8l-.8.8M20.4 21.6l.8-.8" stroke-width="0.9" stroke-opacity="0.4"/><path d="M23.1 14.4h3.4M23.1 15.7h3.4M23.1 17h3.4c0 1.4-1.1 2.5-2.5 2.5h-.9l3.4 3" stroke-width="1.15" stroke-opacity="0.85"/><path d="M29.2 9.8l.35 1 .95.35-.95.35-.35 1-.35-1-.95-.35.95-.35.35-1Z" fill="currentColor" fill-opacity="0.5" stroke="none"/></svg>`,
  };

  function hydrateIcons(root = document) {
    root.querySelectorAll("[data-icon]").forEach((el) => {
      const key = el.getAttribute("data-icon");
      if (ICONS[key]) {
        el.innerHTML = ICONS[key];
      }
    });
  }
  window.SriHydrateIcons = hydrateIcons;
  function initPasswordToggle() {
    const input = document.getElementById("password");
    const button = document.getElementById("toggle-password");

    if (!input || !button) return;

    const updateIcon = () => {
      const visible = input.type === "text";

      button.innerHTML = visible ? ICONS.eyeOff : ICONS.eye;
      button.setAttribute(
        "aria-label",
        visible ? "Hide password" : "Show password",
      );
      button.setAttribute("title", visible ? "Hide password" : "Show password");
      button.setAttribute("aria-pressed", String(visible));
    };

    button.addEventListener("click", () => {
      input.type = input.type === "password" ? "text" : "password";
      updateIcon();
    });

    updateIcon();
  }

  /* ------------------------------------------------------------------------
     2. UTILITY: WATER-DROP RADIAL RIPPLE & SCROLL REVEAL
     ------------------------------------------------------------------------ */
  function spawnRadialRipple(element, event, tone = "blue") {
    const rect = element.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height) * 2.2;
    const ripple = document.createElement("span");
    ripple.className = `click-ripple click-ripple--${tone}`;
    ripple.style.width = `${size}px`;
    ripple.style.height = `${size}px`;

    const clientX =
      event && typeof event.clientX === "number"
        ? event.clientX
        : rect.left + rect.width / 2;
    const clientY =
      event && typeof event.clientY === "number"
        ? event.clientY
        : rect.top + rect.height / 2;

    ripple.style.left = `${clientX - rect.left}px`;
    ripple.style.top = `${clientY - rect.top}px`;
    element.appendChild(ripple);
    setTimeout(() => ripple.remove(), 650);
  }

  function initScrollReveal() {
    const targets = document.querySelectorAll(".reveal-up");
    if (!("IntersectionObserver" in window)) {
      targets.forEach((el) => el.classList.add("is-visible"));
      return;
    }
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 },
    );
    targets.forEach((el) => observer.observe(el));
  }

  /* ------------------------------------------------------------------------
     3. EXPANDING CIRCULAR THEME WAVE & GOLDEN RATIO PHI GUIDES
     ------------------------------------------------------------------------ */
  function applyTheme(theme) {
    const activeTheme = theme === "dark" ? "dark" : "light";
    const targetTheme = activeTheme === "dark" ? "light" : "dark";
    const targetLabel = targetTheme === "dark" ? "Dark mode" : "Light mode";

    document.documentElement.setAttribute("data-theme", activeTheme);
    localStorage.setItem(THEME_STORAGE_KEY, activeTheme);

    const iconMarkup = activeTheme === "dark" ? ICONS.sun : ICONS.moon;

    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
      button.setAttribute("aria-label", `Switch to ${targetLabel}`);
      button.setAttribute("title", `Switch to ${targetLabel}`);
    });

    document.querySelectorAll("[data-theme-icon]").forEach((wrap) => {
      wrap.innerHTML = iconMarkup;
    });

    const shopLabel = document.getElementById("shop-theme-label");
    if (shopLabel) {
      shopLabel.textContent = targetLabel;
    }
  }

  function toggleThemeWithWave(event, triggerBtn) {
    const current =
      document.documentElement.getAttribute("data-theme") || "light";
    const next = current === "dark" ? "light" : "dark";

    const rect = triggerBtn.getBoundingClientRect();
    const x =
      event && event.clientX > 0 ? event.clientX : rect.left + rect.width / 2;
    const y =
      event && event.clientY > 0 ? event.clientY : rect.top + rect.height / 2;
    const maxRadius = Math.hypot(
      Math.max(x, window.innerWidth - x),
      Math.max(y, window.innerHeight - y),
    );

    const root = document.documentElement;
    root.style.setProperty("--wave-x", `${x}px`);
    root.style.setProperty("--wave-y", `${y}px`);
    root.style.setProperty("--wave-radius", `${maxRadius}px`);

    /* 360-degree icon spin with mid-spin scale overshoot */
    document.querySelectorAll("[data-theme-icon]").forEach((wrap) => {
      wrap.classList.remove("is-spinning");
      void wrap.offsetWidth;
      wrap.classList.add("is-spinning");
    });

    const prefersReduced = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    if (document.startViewTransition && !prefersReduced) {
      document.startViewTransition(() => {
        applyTheme(next);
      });
      return;
    }

    /* Fallback circular wave overlay */
    const fallbackWave = document.createElement("div");
    fallbackWave.className = "theme-wave-fallback";
    fallbackWave.style.backgroundColor =
      next === "dark" ? "#0B1220" : "#F4F7FC";
    document.body.appendChild(fallbackWave);

    requestAnimationFrame(() => {
      fallbackWave.classList.add("is-expanding");
    });

    setTimeout(() => {
      applyTheme(next);
      fallbackWave.classList.add("is-fading");
      setTimeout(() => fallbackWave.remove(), 260);
    }, 340);
  }

  function applyPhiGuides(enabled) {
    const overlay = document.getElementById("phi-overlay");
    if (overlay) {
      overlay.classList.toggle("is-active", enabled);
    }
    document.querySelectorAll("[data-phi-toggle]").forEach((btn) => {
      btn.classList.toggle("is-active", enabled);
    });
    localStorage.setItem(PHI_STORAGE_KEY, enabled ? "1" : "0");
  }

  function initThemeAndPhi() {
    const savedTheme =
      localStorage.getItem(THEME_STORAGE_KEY) ||
      document.documentElement.getAttribute("data-theme") ||
      "light";
    applyTheme(savedTheme);

    const savedPhi = localStorage.getItem(PHI_STORAGE_KEY) === "1";
    applyPhiGuides(savedPhi);

    document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
      btn.addEventListener("click", (e) => toggleThemeWithWave(e, btn));
    });

    document.querySelectorAll("[data-phi-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const isCurrentlyActive = localStorage.getItem(PHI_STORAGE_KEY) === "1";
        applyPhiGuides(!isCurrentlyActive);
      });
    });
  }

  /* ------------------------------------------------------------------------
     4. NAVBAR HYDRATION, SLIMMING SCROLL, LINK RIPPLES & MOBILE DRAWER
     ------------------------------------------------------------------------ */
  function initNavbar() {
    const currentPage = document.body.getAttribute("data-page") || "home";
    const desktopNav = document.getElementById("desktop-nav-links");
    const mobileNav = document.getElementById("mobile-nav-links");

    const buildLinks = (container) => {
      if (!container) return;
      container.innerHTML = CFG.navigation
        .map((item) => {
          const isActive = item.id === currentPage ? "is-active" : "";
          return `
            <a href="${item.href}" class="nav-link ${isActive}" data-nav-id="${item.id}">
              <span data-icon="${item.icon}"></span>
              <span>${item.label}</span>
            </a>
          `;
        })
        .join("");
    };

    buildLinks(desktopNav);
    buildLinks(mobileNav);

    /* Radial ripple + pop + color swap on nav link click */
    document.querySelectorAll(".nav-link").forEach((link) => {
      link.addEventListener("click", (e) => {
        spawnRadialRipple(link, e, "blue");
        document
          .querySelectorAll(".nav-link")
          .forEach((l) => l.classList.remove("is-active"));
        link.classList.add("is-active");
        link.classList.remove("is-popping");
        void link.offsetWidth;
        link.classList.add("is-popping");
      });
    });

    document.querySelectorAll("[data-ripple-white]").forEach((btn) => {
      btn.addEventListener("click", (e) => spawnRadialRipple(btn, e, "white"));
    });

    /* Slim navbar on scroll */
    const navbar = document.getElementById("site-navbar");
    const backToTop = document.getElementById("back-to-top-btn");

    const handleScroll = () => {
      const y = window.scrollY;
      if (navbar) {
        navbar.classList.toggle("is-slim", y > 28);
      }
      if (backToTop) {
        backToTop.classList.toggle("is-visible", y > 360);
      }
    };
    window.addEventListener("scroll", handleScroll, { passive: true });
    handleScroll();

    /* Mobile drawer toggle */
    const menuBtn = document.getElementById("mobile-menu-btn");
    const drawer = document.getElementById("mobile-nav-drawer");
    if (menuBtn && drawer) {
      menuBtn.addEventListener("click", () => {
        const open = drawer.classList.toggle("is-open");
        menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
        menuBtn.innerHTML = open ? ICONS.close : ICONS.menu;
      });
    }
  }

  /* ------------------------------------------------------------------------
     5. BALANCED 61.8% / 38.2% FOOTER & BACK TO TOP
     ------------------------------------------------------------------------ */
  function initFooter() {
    document.querySelectorAll("[data-brand-name]").forEach((el) => {
      el.textContent = CFG.brand.name;
    });
    document.querySelectorAll("[data-brand-dot]").forEach((el) => {
      el.textContent = CFG.brand.accentDot;
    });
    document.querySelectorAll("[data-brand-tagline]").forEach((el) => {
      el.textContent = CFG.brand.tagline;
    });

    const trustWrap = document.getElementById("footer-trust-badges");
    if (trustWrap) {
      trustWrap.innerHTML = CFG.trustBadges
        .map(
          (b) => `
          <div class="trust-pill">
            <span class="trust-pill-icon trust-pill-icon--${b.tone}" data-icon="${b.icon}"></span>
            <span>${b.label}</span>
          </div>
        `,
        )
        .join("");
    }

    const contactOptions = [
      {
        label: "WhatsApp",
        value: CFG.contact.whatsappDisplay,
        href: `https://wa.me/${CFG.contact.whatsappNumber}`,
        icon: "whatsapp",
        tileClass: "contact-tile--whatsapp",
      },
      {
        label: "Email",
        value: CFG.contact.email,
        href: `mailto:${CFG.contact.email}`,
        icon: "mail",
        tileClass: "contact-tile--blue",
      },
      {
        label: "Phone",
        value: CFG.contact.phoneDisplay,
        href: `tel:${CFG.contact.phoneRaw}`,
        icon: "phone",
        tileClass: "contact-tile--blue",
      },
      {
        label: "Instagram",
        value: CFG.contact.instagramHandle,
        href: CFG.contact.instagramUrl,
        icon: "instagram",
        tileClass: "contact-tile--pink",
      },
      {
        label: "Google Maps",
        value: CFG.contact.address,
        href: CFG.contact.mapsUrl,
        icon: "mapPin",
        tileClass: "contact-tile--maps",
      },
    ];

    const contactList = document.getElementById("footer-contact-list");
    if (contactList) {
      contactList.innerHTML = contactOptions
        .map(
          (item) => `
          <a href="${item.href}" target="_blank" rel="noopener noreferrer" class="footer-contact-item">
            <span class="contact-tile ${item.tileClass}" data-icon="${item.icon}"></span>
            <span class="contact-meta">
              <span class="contact-meta-label">${item.label}</span>
              <span class="contact-meta-value">${item.value}</span>
            </span>
            <span class="contact-row-arrow" data-icon="arrowRight"></span>
          </a>
        `,
        )
        .join("");

      contactList.querySelectorAll(".footer-contact-item").forEach((row) => {
        row.addEventListener("click", (e) => spawnRadialRipple(row, e, "blue"));
      });
    }

    const pageLinksWrap = document.getElementById("footer-page-links");
    if (pageLinksWrap) {
      const allLinks = [
        ...CFG.navigation.map((n) => ({ label: n.label, href: n.href })),
        ...CFG.legalLinks,
      ];
      pageLinksWrap.innerHTML = allLinks
        .map((l) => `<a href="${l.href}" class="footer-link">${l.label}</a>`)
        .join("");
    }

    const socialsWrap = document.getElementById("footer-socials");
    if (socialsWrap) {
      socialsWrap.innerHTML = contactOptions
        .map(
          (s) => `
          <a href="${s.href}" target="_blank" rel="noopener noreferrer" class="social-circle-btn" aria-label="${s.label}" title="${s.label}">
            <span data-icon="${s.icon}"></span>
          </a>
        `,
        )
        .join("");
    }

    const copyBrand = document.getElementById("footer-copy-brand");
    const copyNote = document.getElementById("footer-copy-note");
    if (copyBrand) {
      copyBrand.textContent = `\u00A9 ${CFG.brand.copyrightYear} ${CFG.brand.name}${CFG.brand.accentDot}`;
    }
    if (copyNote) {
      copyNote.textContent = CFG.brand.copyrightNote;
    }

    const backToTop = document.getElementById("back-to-top-btn");
    if (backToTop) {
      backToTop.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }
  }

  /* ------------------------------------------------------------------------
     6. STRUCTURAL SKELETON CROSSFADE
     ------------------------------------------------------------------------ */
  function initSkeletonTransition() {
    const skeleton = document.getElementById("skeleton-screen");
    const main = document.getElementById("main-content");

    if (!skeleton || !main) return;

    setTimeout(() => {
      skeleton.classList.add("is-fading-out");
      skeleton.setAttribute("aria-busy", "false");
      main.classList.remove("is-loading");

      setTimeout(() => {
        skeleton.hidden = true;
      }, 520);
    }, 420);
  }

  /* ------------------------------------------------------------------------
     7. GLOBAL SLIDE-FROM-LEFT ERROR NOTIFICATION CONTROLLER
     ------------------------------------------------------------------------ */
  let errorDismissTimer = null;

  window.showErrorToast = function (typeOrTitle, customMessage, options = {}) {
    const toast = document.getElementById("global-error-toast");
    const titleEl = document.getElementById("error-toast-title");
    const msgEl = document.getElementById("error-toast-message");
    const progressEl = document.getElementById("error-progress-fill");
    const oversizeAction = document.getElementById("print-oversize-send-btn");

    if (!toast || !titleEl || !msgEl) return;

    const faceIcon = toast.querySelector(".error-face-circle");

    if (faceIcon && options.variant === "success") {
      faceIcon.innerHTML = `
        <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.8"/>
          <path d="M8 14s1.5 2 4 2 4-2 4-2" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
          <path d="M9 9.5h.01M15 9.5h.01" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
        </svg>
      `;
    }

    const preset = CFG.errors[typeOrTitle];
    const title = preset
      ? preset.title
      : typeOrTitle || CFG.errors.default.title;
    const message = preset
      ? preset.message
      : customMessage || CFG.errors.default.message;

    toast.classList.toggle("is-success", options.variant === "success");

    titleEl.textContent = title;
    msgEl.textContent = message;

    if (oversizeAction) {
      oversizeAction.hidden = true;
      oversizeAction.disabled = false;
      oversizeAction.classList.remove("is-launching", "is-dots");
    }

    if (errorDismissTimer) {
      clearTimeout(errorDismissTimer);
      errorDismissTimer = null;
    }

    toast.hidden = false;
    toast.classList.remove("is-visible", "is-exiting");
    void toast.offsetWidth;

    if (progressEl) {
      progressEl.style.transition = "none";
      progressEl.style.transform = "scaleX(1)";
      void progressEl.offsetWidth;

      progressEl.style.transition = "transform 6s linear";
      progressEl.style.transform = "scaleX(0)";
    }

    toast.classList.add("is-visible");

    if (options.sticky) {
      if (progressEl) {
        progressEl.style.transition = "none";
        progressEl.style.transform = "scaleX(1)";
      }

      return;
    }

    errorDismissTimer = window.setTimeout(() => {
      dismissErrorToast();
    }, 6000);
  };

  function dismissErrorToast() {
    const toast = document.getElementById("global-error-toast");
    const oversizeAction = document.getElementById("print-oversize-send-btn");

    if (!toast) return;

    if (errorDismissTimer) {
      clearTimeout(errorDismissTimer);
      errorDismissTimer = null;
    }

    toast.classList.remove("is-visible");
    toast.classList.add("is-exiting");

    window.setTimeout(() => {
      if (!toast.classList.contains("is-visible")) {
        toast.hidden = true;

        if (oversizeAction) {
          oversizeAction.hidden = true;
        }
      }
    }, 340);
  }

  function dismissErrorToast() {
    const toast = document.getElementById("global-error-toast");
    if (!toast) return;
    if (errorDismissTimer) {
      clearTimeout(errorDismissTimer);
      errorDismissTimer = null;
    }
    toast.classList.remove("is-visible");
    toast.classList.add("is-exiting");
  }

  function initErrorToast() {
    const dismissBtn = document.getElementById("error-dismiss-btn");
    if (dismissBtn) {
      dismissBtn.addEventListener("click", dismissErrorToast);
    }
  }

  /* ------------------------------------------------------------------------
     8. HOME PAGE HYDRATION (38.2%/61.8% HERO, SERVICES & CTA BANNER)
     ------------------------------------------------------------------------ */
  function initHomePage() {
    if (document.body.getAttribute("data-page") !== "home") return;

    const h = CFG;
    const badge = document.getElementById("home-hero-badge");
    const titleTop = document.getElementById("home-hero-title-top");
    const titleHi = document.getElementById("home-hero-title-highlight");
    const sub = document.getElementById("home-hero-subtitle");
    const primBtn = document.getElementById("home-hero-primary-btn");
    const primLbl = document.getElementById("home-hero-primary-label");
    const secBtn = document.getElementById("home-hero-secondary-btn");
    const secLbl = document.getElementById("home-hero-secondary-label");
    const trustRow = document.getElementById("home-hero-trust");

    if (badge) badge.textContent = CFG.brand.eyebrow;
    if (titleTop) titleTop.textContent = h.hero.headlineTop;
    if (titleHi) titleHi.textContent = h.hero.headlineHighlight;
    if (sub) sub.textContent = h.hero.subtitle;
    if (primBtn) primBtn.setAttribute("href", h.hero.primaryCta.href);
    if (primLbl) primLbl.textContent = h.hero.primaryCta.label;
    if (secBtn) secBtn.setAttribute("href", h.hero.secondaryCta.href);
    if (secLbl) secLbl.textContent = h.hero.secondaryCta.label;

    if (trustRow) {
      trustRow.innerHTML = CFG.trustBadges
        .map(
          (b) => `
          <div class="trust-pill">
            <span class="trust-pill-icon trust-pill-icon--${b.tone}" data-icon="${b.icon}"></span>
            <span>${b.label}</span>
          </div>
        `,
        )
        .join("");
    }
    const showcase = document.getElementById("home-golden-showcase");

    if (showcase) {
      const sc = h.hero.showcase;
      const adSlots = sc.adSlots || {};
      const servicesHref = h.hero.primaryCta.href;

      showcase.innerHTML = `
        <div
          class="fib-cell fib-cell--primary"
          data-ad-slot="primary"
        ></div>

        <div class="fib-right-stack">
          <div
            class="fib-cell fib-cell--upper"
            data-ad-slot="upper"
          ></div>

          <div class="fib-bottom-row">
            <div
              class="fib-cell fib-cell--lower"
              data-ad-slot="lower"
            ></div>

            <div class="fib-small-stack">
              <div
                class="fib-cell fib-cell--small"
                data-ad-slot="smallest"
              ></div>

              <a
                href="${servicesHref}"
                class="fib-cell fib-services-link"
                aria-label="Explore SRI Printers services"
              >
                <span class="fib-arrow-circle">
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2.1"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                  >
                    <path d="M5 12h14"></path>
                    <path d="m13 6 6 6-6 6"></path>
                  </svg>
                </span>
              </a>
            </div>
          </div>
        </div>
      `;

      const escapeAdValue = (value) =>
        String(value ?? "").replace(
          /[&<>"']/g,
          (character) =>
            ({
              "&": "&amp;",
              "<": "&lt;",
              ">": "&gt;",
              '"': "&quot;",
              "'": "&#39;",
            })[character],
        );

      const getAds = (key) => {
        const items = Array.isArray(adSlots[key]) ? adSlots[key] : [];

        return items.filter((item) => {
          return (
            item &&
            typeof item.image === "string" &&
            /^(\/(?!\/)|https?:\/\/)/i.test(item.image.trim())
          );
        });
      };

      const slots = [
        {
          key: "primary",
          element: showcase.querySelector('[data-ad-slot="primary"]'),
        },
        {
          key: "upper",
          element: showcase.querySelector('[data-ad-slot="upper"]'),
        },
        {
          key: "lower",
          element: showcase.querySelector('[data-ad-slot="lower"]'),
        },
        {
          key: "smallest",
          element: showcase.querySelector('[data-ad-slot="smallest"]'),
        },
      ];

      const skeleton = `
        <div class="fib-skeleton" aria-hidden="true">
          <span class="fib-skeleton-label"></span>
          <div class="fib-skeleton-content">
            <span class="fib-skeleton-line fib-line-long"></span>
            <span class="fib-skeleton-line fib-line-medium"></span>
            <span class="fib-skeleton-line fib-line-short"></span>
          </div>
          <span class="fib-skeleton-media"></span>
        </div>
      `;

      const renderSlot = (slot, index, animate = false) => {
        const ads = getAds(slot.key);
        const element = slot.element;

        if (!element) return;

        if (!ads.length) {
          element.innerHTML = skeleton;
          element.removeAttribute("data-has-ad");
          return;
        }

        const ad = ads[index % ads.length];
        const image = escapeAdValue(ad.image.trim());
        const title = escapeAdValue(ad.title);
        const description = escapeAdValue(ad.description);
        const alt = escapeAdValue(ad.alt || ad.title || "Advertisement");
        const rawHref = String(ad.href || "").trim();

        const internalLink =
          rawHref.startsWith("/") && !rawHref.startsWith("//");
        const externalLink = /^https?:\/\//i.test(rawHref);
        const safeHref =
          internalLink || externalLink ? escapeAdValue(rawHref) : "";

        const openingTag = safeHref
          ? `<a
              class="fib-ad-link"
              href="${safeHref}"
              ${externalLink ? 'target="_blank" rel="noopener noreferrer"' : ""}
            >`
          : `<div class="fib-ad-link">`;

        const closingTag = safeHref ? "</a>" : "</div>";

        const caption =
          title || description
            ? `
            <div class="fib-ad-caption">
              ${title ? `<strong>${title}</strong>` : ""}
              ${description ? `<span>${description}</span>` : ""}
            </div>
          `
            : "";

        element.innerHTML = `
          ${openingTag}
            <img
              class="fib-ad-image"
              src="${image}"
              alt="${alt}"
              ${slot.key === "primary" ? 'fetchpriority="high"' : 'loading="lazy"'}
              decoding="async"
            >
            ${caption}
          ${closingTag}
        `;

        element.setAttribute("data-has-ad", "true");

        if (animate) {
          element.classList.remove("fib-ad-changing");
          void element.offsetWidth;
          element.classList.add("fib-ad-changing");
        }
      };

      let currentAd = 0;

      const renderAds = (animate = false) => {
        slots.forEach((slot) => {
          const ads = getAds(slot.key);
          renderSlot(slot, currentAd, animate && ads.length > 1);
        });
      };

      renderAds();

      const hasMultipleAds = slots.some((slot) => getAds(slot.key).length > 1);

      const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)",
      ).matches;

      if (hasMultipleAds && !reducedMotion) {
        window.setInterval(() => {
          if (
            document.hidden ||
            showcase.matches(":hover") ||
            showcase.contains(document.activeElement)
          ) {
            return;
          }

          currentAd += 1;
          renderAds(true);
        }, 6000);
      }

      const servicesLink = showcase.querySelector(".fib-services-link");

      servicesLink.addEventListener("click", (event) => {
        if (
          event.button !== 0 ||
          event.metaKey ||
          event.ctrlKey ||
          event.shiftKey ||
          event.altKey
        ) {
          return;
        }

        event.preventDefault();

        if (servicesLink.classList.contains("is-activating")) return;

        if (reducedMotion) {
          window.location.assign(servicesLink.href);
          return;
        }

        servicesLink.classList.add("is-activating");

        window.setTimeout(() => {
          window.location.assign(servicesLink.href);
        }, 300);
      });
    }

    const srvEyebrow = document.getElementById("home-services-eyebrow");
    const srvTitle = document.getElementById("home-services-title");
    const servicesSection = CFG.servicesSection;

    if (srvEyebrow) srvEyebrow.textContent = servicesSection.eyebrow;
    if (srvTitle) srvTitle.textContent = servicesSection.title;
  }

  /* ------------------------------------------------------------------------
     9. PRINT STUDIO PAGE (UPLOAD PROGRESS, OPTIONS & MORPHING PAY BUTTON)
     ------------------------------------------------------------------------ */
  function initPrintPage() {
    if (document.body.getAttribute("data-page") !== "print") return;
    const paymentStatus = new URLSearchParams(window.location.search).get(
      "payment",
    );

    if (paymentStatus === "success") {
      window.showErrorToast(
        "Payment successful",
        "Your print request has been received.",
        { variant: "success" },
      );

      window.history.replaceState({}, document.title, window.location.pathname);
    }
    const pCfg = CFG.print;
    document.getElementById("print-eyebrow").textContent = pCfg.eyebrow;
    document.getElementById("print-title").textContent = pCfg.title;
    document.getElementById("print-subtitle").textContent = pCfg.subtitle;
    document.getElementById("accepted-formats-pill").textContent =
      `Accepted formats: ${pCfg.acceptedExtensions.join(", ")}`;
    document.getElementById("summary-delivery-note").textContent =
      pCfg.deliveryNote;

    const stepsGrid = document.getElementById("print-steps-grid");
    if (stepsGrid) {
      stepsGrid.innerHTML = pCfg.steps
        .map(
          (s) => `
          <article class="surface-card step-card">
            <div class="step-num-circle">${s.step}</div>
            <h3 class="step-card-title">${s.title}</h3>
            <p class="step-card-desc">${s.description}</p>
          </article>
        `,
        )
        .join("");
    }

    const state = {
      pendingFile: null,
      uploadedDoc: null,
      colorMode: "bw",
      sides: "single",
      copies: 1,
      paymentSubmitting: false,
      uploadInProgress: false,
      uploadRequest: null,
      uploadSequence: 0,
      oversizedFile: null,
      sendingOversizedFile: false,
    };

    const uploadZone = document.getElementById("upload-zone-card");
    const fileInput = document.getElementById("doc-file-input");
    const chooseBtn = document.getElementById("choose-file-btn");

    const progCard = document.getElementById("upload-progress-card");
    const progFilename = document.getElementById("up-prog-filename");
    const progStats = document.getElementById("up-prog-filestats");
    const statusText = document.getElementById("up-status-text");
    const percentText = document.getElementById("up-percent-text");
    const progressFill = document.getElementById("up-progress-fill");
    const warningStrip = document.getElementById("up-warning-strip");
    const startUploadBtn = document.getElementById("start-upload-btn");

    const oversizeSendBtn = document.getElementById("print-oversize-send-btn");
    const oversizeMailbox = document.getElementById("print-oversize-mailbox");

    const previewCard = document.getElementById("doc-preview-card");
    const previewName = document.getElementById("preview-doc-name");
    const previewMeta = document.getElementById("preview-doc-meta");
    const removeDocBtn = document.getElementById("remove-doc-btn");
    const pageSelectArea = document.getElementById("page-select-area");
    const allPagesCheckbox = document.getElementById("print-all-pages");
    const customPageRange = document.getElementById("custom-page-range");
    const rangeStartInput = document.getElementById("page-range-start");
    const rangeEndInput = document.getElementById("page-range-end");
    const rangeError = document.getElementById("page-range-error");
    const optionsWrapper = document.getElementById("print-options-wrapper");

    const sumEmpty = document.getElementById("summary-empty-box");
    const sumDetails = document.getElementById("summary-details");
    const sumDocName = document.getElementById("sum-doc-name");
    const sumPages = document.getElementById("sum-pages");
    const sumColor = document.getElementById("sum-color");
    const sumSides = document.getElementById("sum-sides");
    const sumCopies = document.getElementById("sum-copies");
    const sumTotal = document.getElementById("sum-total-price");

    const payBtn = document.getElementById("proceed-pay-btn");
    const payCaption = document.getElementById("pay-status-caption");

    fileInput.setAttribute(
      "accept",
      pCfg.acceptedExtensions.map((ext) => `.${ext}`).join(","),
    );

    function formatSize(bytes) {
      if (bytes < 1024) return `${bytes} B`;
      if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
      return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
    }

    function resetUploadProgressUI() {
      statusText.textContent = "Ready to upload";
      percentText.textContent = "0%";
      progressFill.style.width = "0%";
      progressFill.className = "up-fill";
      warningStrip.classList.remove("is-collapsed");

      startUploadBtn.hidden = true;
      startUploadBtn.disabled = false;
      startUploadBtn.className = "up-action-btn";
      startUploadBtn.innerHTML = `<span>Retry upload</span>`;
    }

    function handleIncomingFile(file) {
      if (!file) return;

      if (state.oversizedFile) {
        dismissErrorToast();
      }

      clearUploadedDocument();

      const ext = file.name.split(".").pop().toLowerCase();
      const maxBytes = Number(pCfg.maxFileSizeMB) * 1024 * 1024;

      if (file.size > maxBytes) {
        state.oversizedFile = file;

        window.showErrorToast(
          "File too large",
          `${file.name} is ${formatSize(file.size)}. The online print upload limit is ${pCfg.maxFileSizeMB} MB. Send it through WhatsApp instead.`,
          { sticky: true },
        );

        if (oversizeSendBtn) {
          oversizeSendBtn.hidden = false;
        }

        return;
      }

      if (!pCfg.acceptedExtensions.includes(ext)) {
        window.showErrorToast(
          "Unsupported file",
          `The .${ext} format is not supported. Accepted formats: ${pCfg.acceptedExtensions.join(", ")}.`,
        );
        return;
      }

      if (file.size <= 0) {
        window.showErrorToast(
          "Empty file",
          "The selected document is empty. Choose another file.",
        );
        return;
      }

      state.pendingFile = {
        file,
        name: file.name,
        sizeText: formatSize(file.size),
      };

      previewCard.hidden = true;
      optionsWrapper.classList.remove("is-expanded");
      sumEmpty.hidden = false;
      sumDetails.hidden = true;
      payBtn.disabled = true;

      progFilename.textContent = file.name;
      progStats.textContent = `${state.pendingFile.sizeText} · Uploading automatically`;

      resetUploadProgressUI();

      progCard.hidden = false;
      progCard.scrollIntoView({
        behavior: "smooth",
        block: "nearest",
      });

      window.requestAnimationFrame(() => {
        if (state.pendingFile && state.pendingFile.file === file) {
          runRealUpload();
        }
      });
    }

    function runRealUpload() {
      if (!state.pendingFile || state.uploadInProgress) return;

      resetUploadProgressUI();

      state.uploadInProgress = true;

      const uploadId = ++state.uploadSequence;

      startUploadBtn.hidden = true;
      startUploadBtn.disabled = true;

      startUploadBtn.classList.add("is-uploading");
      startUploadBtn.innerHTML = `<span>Uploading document...</span>`;

      statusText.textContent = "Uploading";
      progressFill.classList.add("is-active");

      const formData = new FormData();
      formData.append("document", state.pendingFile.file);

      const xhr = new XMLHttpRequest();

      xhr.open("POST", "/print/api/upload");

      xhr.setRequestHeader(
        "X-CSRFToken",
        document.querySelector('meta[name="csrf-token"]')?.content || "",
      );

      xhr.upload.addEventListener("progress", (event) => {
        if (uploadId !== state.uploadSequence) return;
        if (!event.lengthComputable) return;

        const percent = Math.min(
          95,
          Math.round((event.loaded / event.total) * 100),
        );

        percentText.textContent = `${percent}%`;
        progressFill.style.width = `${percent}%`;

        if (percent < 35) {
          statusText.textContent = "Uploading";
        } else if (percent < 75) {
          statusText.textContent = "Transferring";
        } else {
          statusText.textContent = "Processing document";
        }
      });

      xhr.addEventListener("load", () => {
        if (uploadId !== state.uploadSequence) return;

        state.uploadRequest = null;
        state.uploadInProgress = false;

        let data;

        try {
          data = JSON.parse(xhr.responseText);
        } catch {
          handleUploadError("The server returned an invalid response.");
          return;
        }

        if (data.redirect) {
          window.location.assign(data.redirect);
          return;
        }

        if (xhr.status < 200 || xhr.status >= 300 || !data.success) {
          handleUploadError(data.message || "Unable to upload your document.");
          return;
        }

        percentText.textContent = "100%";
        progressFill.style.width = "100%";

        progressFill.classList.remove("is-active");
        progressFill.classList.add("is-success");

        statusText.textContent = "Upload complete";
        warningStrip.classList.add("is-collapsed");

        progStats.textContent = `${formatSize(data.file_size)} · Upload complete`;

        finalizeUploadedDocument(data);
      });

      xhr.addEventListener("error", () => {
        if (uploadId !== state.uploadSequence) return;

        state.uploadRequest = null;
        state.uploadInProgress = false;

        handleUploadError("Network error while uploading your document.");
      });

      state.uploadRequest = xhr;
      xhr.send(formData);
    }

    function handleUploadError(message) {
      state.uploadInProgress = false;
      state.uploadRequest = null;

      resetUploadProgressUI();

      statusText.textContent = "Upload failed";
      progressFill.classList.add("is-failed");

      progStats.textContent = `${state.pendingFile?.sizeText || ""} · Upload failed`;

      startUploadBtn.hidden = false;
      startUploadBtn.disabled = false;
      startUploadBtn.className = "up-action-btn is-failed";
      startUploadBtn.innerHTML = `<span>Retry upload</span>`;

      window.showErrorToast("Upload failed", message);
    }

    function sendOversizedFile() {
      const file = state.oversizedFile;

      if (
        !file ||
        state.sendingOversizedFile ||
        !oversizeSendBtn ||
        !oversizeMailbox
      ) {
        return;
      }

      const whatsappNumber = String(CFG.contact.whatsappNumber || "").replace(
        /\D/g,
        "",
      );

      const message = [
        `Hello ${CFG.brand.name},`,
        "I want to place a print order.",
        `File: ${file.name}`,
        `Size: ${formatSize(file.size)}`,
        "This document is larger than the website's online upload limit.",
        "Please help me arrange printing. If the document was not attached automatically, I will attach it in this chat.",
      ].join("\n");

      const whatsappUrl = whatsappNumber
        ? `https://wa.me/${whatsappNumber}?text=${encodeURIComponent(message)}`
        : "";

      let sharePromise = null;

      try {
        if (
          typeof navigator.share === "function" &&
          typeof navigator.canShare === "function" &&
          navigator.canShare({ files: [file] })
        ) {
          sharePromise = navigator.share({
            files: [file],
            title: `Print request - ${file.name}`,
            text: message,
          });
        }
      } catch (error) {
        console.warn("File sharing is unavailable:", error);
      }

      let fallbackWindow = null;

      if (!sharePromise) {
        if (!whatsappUrl) {
          window.showErrorToast(
            "WhatsApp unavailable",
            "The shop WhatsApp number has not been configured. Please contact the shop.",
          );
          return;
        }

        fallbackWindow = window.open("about:blank", "_blank");

        if (fallbackWindow) {
          fallbackWindow.opener = null;
        }
      }

      state.sendingOversizedFile = true;

      oversizeSendBtn.disabled = true;
      oversizeSendBtn.classList.add("is-launching", "is-dots");

      let animationFinished = false;
      let shareResult = sharePromise ? null : "fallback";
      let navigationHandled = false;

      function finishSending() {
        if (!animationFinished || navigationHandled) return;
        if (sharePromise && shareResult === null) return;

        navigationHandled = true;

        state.sendingOversizedFile = false;

        oversizeSendBtn.disabled = false;
        oversizeSendBtn.classList.remove("is-launching", "is-dots");

        oversizeMailbox.classList.remove("is-gliding", "is-zooming");

        if (sharePromise) {
          if (shareResult === "shared") {
            dismissErrorToast();
            return;
          }

          if (shareResult === "cancelled") {
            return;
          }

          if (shareResult === "failed") {
            if (whatsappUrl) {
              dismissErrorToast();
              window.location.assign(whatsappUrl);
            } else {
              window.showErrorToast(
                "Unable to share the file",
                "File sharing failed, and the shop WhatsApp number is not configured.",
              );
            }

            return;
          }
        }

        dismissErrorToast();

        if (fallbackWindow && !fallbackWindow.closed) {
          fallbackWindow.location.href = whatsappUrl;
        } else {
          window.location.assign(whatsappUrl);
        }
      }

      window.setTimeout(() => {
        oversizeSendBtn.classList.remove("is-dots");
        oversizeMailbox.classList.add("is-gliding");

        window.setTimeout(() => {
          oversizeMailbox.classList.remove("is-gliding");
          oversizeMailbox.classList.add("is-zooming");

          window.setTimeout(() => {
            oversizeMailbox.classList.remove("is-zooming");

            animationFinished = true;
            finishSending();
          }, 520);
        }, 360);
      }, 950);

      if (sharePromise) {
        Promise.resolve(sharePromise)
          .then(() => {
            shareResult = "shared";
            finishSending();
          })
          .catch((error) => {
            shareResult =
              error && error.name === "AbortError" ? "cancelled" : "failed";

            finishSending();
          });
      }
    }

    function finalizeUploadedDocument(uploadData) {
      state.uploadedDoc = {
        name: uploadData.filename,
        sizeText: formatSize(uploadData.file_size),
        pages: Number(uploadData.page_count),
        uploadToken: uploadData.upload_token,
      };

      previewName.textContent = state.uploadedDoc.name;
      previewMeta.textContent = `${state.uploadedDoc.pages} ${state.uploadedDoc.pages === 1 ? "page" : "pages"} · ${state.uploadedDoc.sizeText}`;

      if (state.uploadedDoc.pages > 1) {
        pageSelectArea.hidden = false;

        allPagesCheckbox.checked = true;
        customPageRange.hidden = true;

        rangeStartInput.min = "0";
        rangeStartInput.max = String(state.uploadedDoc.pages);
        rangeStartInput.value = "0";

        rangeEndInput.min = "1";
        rangeEndInput.max = String(state.uploadedDoc.pages);
        rangeEndInput.value = String(state.uploadedDoc.pages);

        rangeError.hidden = true;
        rangeError.textContent = "";
      } else {
        pageSelectArea.hidden = true;
      }

      previewCard.hidden = false;
      optionsWrapper.classList.add("is-expanded");
      payBtn.disabled = false;

      updateOrderSummary();
    }

    function clearUploadedDocument() {
      const uploadToken = state.uploadedDoc?.uploadToken;

      state.uploadSequence += 1;

      if (
        state.uploadRequest &&
        state.uploadRequest.readyState !== XMLHttpRequest.DONE
      ) {
        state.uploadRequest.abort();
      }

      state.uploadRequest = null;
      state.uploadInProgress = false;

      if (uploadToken) {
        fetch("/print/api/upload/cancel", {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken":
              document.querySelector('meta[name="csrf-token"]')?.content || "",
          },
          body: JSON.stringify({
            upload_token: uploadToken,
          }),
        }).catch(() => {});
      }

      state.pendingFile = null;
      state.uploadedDoc = null;
      state.oversizedFile = null;
      state.sendingOversizedFile = false;

      fileInput.value = "";

      progCard.hidden = true;
      previewCard.hidden = true;

      optionsWrapper.classList.remove("is-expanded");

      pageSelectArea.hidden = true;
      allPagesCheckbox.checked = true;
      customPageRange.hidden = true;
      rangeStartInput.value = "0";
      rangeEndInput.value = "1";
      rangeError.hidden = true;
      rangeError.textContent = "";

      sumEmpty.hidden = false;
      sumDetails.hidden = true;

      payBtn.disabled = true;
      payCaption.textContent = "";

      resetUploadProgressUI();

      if (oversizeSendBtn) {
        oversizeSendBtn.hidden = true;
        oversizeSendBtn.disabled = false;
        oversizeSendBtn.classList.remove("is-launching", "is-dots");
      }

      if (oversizeMailbox) {
        oversizeMailbox.classList.remove("is-gliding", "is-zooming");
      }
    }

    function updateOrderSummary() {
      if (!state.uploadedDoc) return;

      sumEmpty.hidden = true;
      sumDetails.hidden = false;

      const totalPages = state.uploadedDoc.pages;
      const isAllPages = allPagesCheckbox.checked;

      let pageCount = totalPages;
      let rangeStart = null;
      let rangeEnd = null;
      let validSelection = true;

      if (!isAllPages) {
        rangeStart = Number(rangeStartInput.value);
        rangeEnd = Number(rangeEndInput.value);

        validSelection =
          rangeStartInput.value.trim() !== "" &&
          rangeEndInput.value.trim() !== "" &&
          Number.isInteger(rangeStart) &&
          Number.isInteger(rangeEnd) &&
          rangeStart >= 0 &&
          rangeEnd > rangeStart &&
          rangeEnd <= totalPages;

        if (validSelection) {
          pageCount = rangeEnd - rangeStart;
        }
      }

      rangeError.hidden = isAllPages || validSelection;

      if (!isAllPages && !validSelection) {
        rangeError.textContent = `Enter a valid range. Start must be 0 or greater, end must be greater than start and cannot exceed ${totalPages}.`;
      }

      const rate =
        state.colorMode === "color"
          ? pCfg.pricing.colorPerPage
          : pCfg.pricing.bwPerPage;

      const total = pageCount * rate * state.copies;

      sumDocName.textContent = state.uploadedDoc.name;

      sumPages.textContent = isAllPages
        ? `All (${totalPages})`
        : validSelection
          ? `${rangeStart} to ${rangeEnd} (${pageCount} pages)`
          : "Invalid range";

      sumColor.textContent =
        state.colorMode === "color" ? "Colour" : "Black and white";

      sumSides.textContent =
        state.sides === "double" ? "Double-sided" : "Single-sided";

      sumCopies.textContent = String(state.copies);

      sumTotal.textContent = validSelection
        ? `${pCfg.pricing.currencySymbol}${Number(total).toFixed(2)}`
        : "—";

      payBtn.disabled = !validSelection || state.paymentSubmitting;
    }

    /* Page Range Selection */
    allPagesCheckbox.addEventListener("change", () => {
      customPageRange.hidden = allPagesCheckbox.checked;
      rangeError.hidden = true;
      updateOrderSummary();
    });

    rangeStartInput.addEventListener("input", updateOrderSummary);
    rangeEndInput.addEventListener("input", updateOrderSummary);

    /* Drag & Drop + File Picker Events */
    chooseBtn.addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", (e) => {
      if (e.target.files && e.target.files[0]) {
        handleIncomingFile(e.target.files[0]);
      }
    });

    ["dragenter", "dragover"].forEach((evt) => {
      uploadZone.addEventListener(evt, (e) => {
        e.preventDefault();
        uploadZone.classList.add("is-dragover");
      });
    });

    ["dragleave", "drop"].forEach((evt) => {
      uploadZone.addEventListener(evt, (e) => {
        e.preventDefault();
        uploadZone.classList.remove("is-dragover");
      });
    });

    uploadZone.addEventListener("drop", (e) => {
      const file =
        e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
      if (file) handleIncomingFile(file);
    });

    startUploadBtn.addEventListener("click", runRealUpload);

    if (oversizeSendBtn) {
      oversizeSendBtn.addEventListener("click", sendOversizedFile);
    }

    removeDocBtn.addEventListener("click", clearUploadedDocument);
    /* Option Toggles & Copies Stepper */
    document
      .querySelectorAll("#color-mode-group .option-toggle-btn")
      .forEach((btn) => {
        btn.addEventListener("click", () => {
          document
            .querySelectorAll("#color-mode-group .option-toggle-btn")
            .forEach((b) => b.classList.remove("is-active"));
          btn.classList.add("is-active");
          state.colorMode = btn.getAttribute("data-color");
          updateOrderSummary();
        });
      });

    document
      .querySelectorAll("#sides-group .option-toggle-btn")
      .forEach((btn) => {
        btn.addEventListener("click", () => {
          document
            .querySelectorAll("#sides-group .option-toggle-btn")
            .forEach((b) => b.classList.remove("is-active"));
          btn.classList.add("is-active");
          state.sides = btn.getAttribute("data-sides");
          updateOrderSummary();
        });
      });

    const copiesMinus = document.getElementById("copies-minus-btn");
    const copiesPlus = document.getElementById("copies-plus-btn");
    const copiesVal = document.getElementById("copies-value");

    const syncCopies = () => {
      copiesVal.textContent = String(state.copies);
      copiesMinus.disabled = state.copies <= 1;
      copiesPlus.disabled = state.copies >= pCfg.maxCopies;
      updateOrderSummary();
    };

    copiesMinus.addEventListener("click", () => {
      if (state.copies > 1) {
        state.copies -= 1;
        syncCopies();
      }
    });

    copiesPlus.addEventListener("click", () => {
      if (state.copies < pCfg.maxCopies) {
        state.copies += 1;
        syncCopies();
      }
    });

    /* Morphing Proceed to Pay Button Sequence */

    /* Morphing Proceed to Pay Button Sequence */

    const payFaceWrap = payBtn.querySelector(".pay-face-wrap");

    function buildOutcomeFaceSvg(isSuccess) {
      const mouthPath = isSuccess
        ? "M8.5 14.5c1 1.5 2.2 2.2 3.5 2.2s2.5-.7 3.5-2.2"
        : "M8.5 16c1-1.5 2.2-2.2 3.5-2.2s2.5.7 3.5 2.2";

      return `
        <svg class="pay-face-svg" viewBox="0 0 24 24" fill="none"
             stroke="currentColor" stroke-width="2" stroke-linecap="round">
          <circle class="pay-face-head" cx="12" cy="12" r="10"
                  transform="rotate(-90 12 12)"></circle>
          <circle class="pay-face-eye" cx="9" cy="9.5" r="1.1"
                  fill="currentColor" stroke="none"></circle>
          <circle class="pay-face-eye" cx="15" cy="9.5" r="1.1"
                  fill="currentColor" stroke="none"></circle>
          <path class="pay-face-mouth" d="${mouthPath}"></path>
        </svg>
      `;
    }

    function resetPayButton() {
      payBtn.className = "morph-pay-btn";
      payFaceWrap.innerHTML = "";
      payCaption.textContent = "";
      payCaption.className = "pay-status-caption";
      payBtn.disabled = !state.uploadedDoc;
      state.paymentSubmitting = false;
    }

    async function startPrintPayment() {
      if (
        !state.uploadedDoc ||
        !state.uploadedDoc.uploadToken ||
        state.paymentSubmitting
      ) {
        return;
      }

      state.paymentSubmitting = true;
      payBtn.disabled = true;

      payBtn.className = "morph-pay-btn is-circle is-loading";
      payFaceWrap.innerHTML = "";
      payCaption.textContent = "Preparing your print order...";
      payCaption.className = "pay-status-caption is-visible";

      try {
        const csrfToken =
          document.querySelector('meta[name="csrf-token"]')?.content || "";

        const response = await fetch("/print/api/orders", {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken,
          },
          body: JSON.stringify({
            upload_token: state.uploadedDoc.uploadToken,
            page_selection: allPagesCheckbox.checked ? "all" : "range",
            page_range_start: allPagesCheckbox.checked
              ? null
              : Number(rangeStartInput.value),
            page_range_end: allPagesCheckbox.checked
              ? null
              : Number(rangeEndInput.value),
            print_type: state.colorMode,
            sides: state.sides,
            copies: state.copies,
          }),
        });

        const data = await response.json();

        if (data.redirect) {
          window.location.assign(data.redirect);
          return;
        }

        if (!response.ok || !data.success) {
          throw new Error(
            data.message || data.error || "Unable to create your print order.",
          );
        }

        if (!data.payment_url) {
          throw new Error("Payment page URL was not returned.");
        }

        payBtn.className = "morph-pay-btn is-circle is-success";
        payFaceWrap.innerHTML = buildOutcomeFaceSvg(true);

        payCaption.textContent = "Order prepared. Redirecting to payment...";
        payCaption.className = "pay-status-caption is-visible";

        window.setTimeout(() => {
          window.location.assign(data.payment_url);
        }, 650);
      } catch (error) {
        console.error("Print order error:", error);

        payBtn.className = "morph-pay-btn is-circle is-failed";
        payFaceWrap.innerHTML = buildOutcomeFaceSvg(false);

        payCaption.textContent =
          error.message || "Order failed. Please try again.";

        payCaption.className = "pay-status-caption is-visible is-error";

        window.showErrorToast("payment");

        window.setTimeout(resetPayButton, 2200);
      }
    }

    payBtn.addEventListener("click", startPrintPayment);
  }

  /* ------------------------------------------------------------------------
     10. STATIONERY SHOP PAGE (SKELETON, 61.8/38.2 SEARCH/SORT & CART)
     ------------------------------------------------------------------------ */

  function initShopPage() {
    if (document.body.getAttribute("data-page") !== "shop") return;

    const sCfg = CFG.shop;

    const eyebrow = document.getElementById("shop-eyebrow");
    const title = document.getElementById("shop-title");
    const searchInput = document.getElementById("shop-search-input");
    const sortSelect = document.getElementById("shop-sort-select");
    const tabsRow = document.getElementById("shop-category-tabs");
    const grid = document.getElementById("shop-products-grid");
    const cartBar = document.getElementById("shop-cart-bar");
    const cartSummary = document.getElementById("shop-cart-summary");
    const headerCartCount = document.getElementById("shop-header-cart-count");

    eyebrow.textContent = sCfg.eyebrow;
    title.textContent = sCfg.title;

    searchInput.placeholder = sCfg.searchPlaceholder;

    sortSelect.innerHTML = sCfg.sortOptions
      .map((opt) => `<option value="${opt.id}">${opt.label}</option>`)
      .join("");

    const state = {
      products: [],
      categories: [],
      category: "all",
      query: "",
      sort: "featured",
    };

    function escapeHTML(value) {
      return String(value).replace(
        /[&<>"']/g,
        (char) =>
          ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;",
          })[char],
      );
    }

    function renderSkeletons() {
      let html = "";

      for (let i = 0; i < 8; i++) {
        html += `
             <div class="product-sk-card">
               <div class="sk-block product-sk-img"></div>
               <div class="sk-block product-sk-cat"></div>
               <div class="sk-block product-sk-title"></div>
               <div class="sk-block product-sk-desc-1"></div>
               <div class="sk-block product-sk-desc-2"></div>
               <div class="sk-block product-sk-price"></div>
               <div class="sk-block product-sk-btn"></div>
             </div>
           `;
      }

      grid.innerHTML = html;
    }

    function updateCartBar() {
      const items = window.SriCart.getCartItems(state.products);

      const count = items.reduce((sum, item) => sum + item.quantity, 0);

      const total = items.reduce((sum, item) => sum + item.line_total, 0);

      if (headerCartCount) {
        headerCartCount.textContent = count;
        headerCartCount.classList.toggle("has-items", count > 0);
      }

      if (count > 0) {
        cartSummary.innerHTML = `
             ${count} ${count === 1 ? "item" : "items"} ·
             <span>${window.SriCart.formatMoney(total)}</span>
           `;

        cartBar.classList.add("is-visible");
      } else {
        cartBar.classList.remove("is-visible");
      }
    }

    function renderCategoryTabs() {
      const categories = [
        { id: "all", label: "All Items" },
        ...state.categories,
      ];

      tabsRow.innerHTML = categories
        .map(
          (cat) => `
           <button
             type="button"
             class="category-tab ${
               state.category === cat.id ? "is-active" : ""
             }"
             data-cat-id="${escapeHTML(cat.id)}"
             role="tab"
           >
             ${escapeHTML(cat.label)}
           </button>
         `,
        )
        .join("");
    }

    function renderProducts() {
      const cart = window.SriCart.getCart();

      let products = [...state.products];

      if (state.category !== "all") {
        products = products.filter(
          (product) => product.category === state.category,
        );
      }

      if (state.query.trim()) {
        const query = state.query.trim().toLowerCase();

        products = products.filter(
          (product) =>
            product.title.toLowerCase().includes(query) ||
            product.description.toLowerCase().includes(query) ||
            product.categoryLabel.toLowerCase().includes(query),
        );
      }

      if (state.sort === "price-asc") {
        products.sort((a, b) => a.price - b.price);
      } else if (state.sort === "price-desc") {
        products.sort((a, b) => b.price - a.price);
      } else if (state.sort === "name-asc") {
        products.sort((a, b) => a.title.localeCompare(b.title));
      }

      if (!products.length) {
        grid.innerHTML = `
          <div class="empty-shop-state">
            No products found matching your search.
          </div>
        `;
        return;
      }

      grid.innerHTML = products
        .map((product) => {
          const qty = Number(cart[String(product.id)]) || 0;
          const imagePath = String(product.image || "").trim();

          const safeImageUrl =
            imagePath.startsWith("/") && !imagePath.startsWith("//")
              ? escapeHTML(imagePath)
              : "";

          const controls =
            qty === 0
              ? `
                <button
                  type="button"
                  class="add-to-cart-btn"
                  data-add-id="${product.id}"
                >
                  ${ICONS.plus}
                  <span>Add to cart</span>
                </button>
              `
              : `
                <div class="cart-qty-pill">
                  <button
                    type="button"
                    class="cart-qty-btn"
                    data-dec-id="${product.id}"
                    aria-label="Decrease quantity"
                  >-</button>

                  <span class="cart-qty-count">${qty}</span>

                  <button
                    type="button"
                    class="cart-qty-btn"
                    data-inc-id="${product.id}"
                    aria-label="Increase quantity"
                  >+</button>
                </div>
              `;

          const imageMarkup = safeImageUrl
            ? `
              <button
                type="button"
                class="product-visual-box product-image-trigger"
                data-image-zoom
                data-image-title="${escapeHTML(product.title)}"
                aria-label="Zoom ${escapeHTML(product.title)} image"
                aria-pressed="false"
              >
                <img
                  class="product-image"
                  src="${safeImageUrl}"
                  alt="${escapeHTML(product.title)}"
                  loading="lazy"
                  decoding="async"
                >

                <span
                  class="product-image-fallback"
                  hidden
                  aria-hidden="true"
                >
                  ${ICONS[product.icon] || ICONS.document}
                </span>
              </button>
            `
            : `
              <div class="product-visual-box">
                <span class="product-image-fallback" aria-hidden="true">
                  ${ICONS[product.icon] || ICONS.document}
                </span>
              </div>
            `;

          return `
            <article class="product-card">
              <div>
                ${imageMarkup}

                <div style="margin-top: 0.75rem;">
                  <div class="product-cat-label">
                    ${escapeHTML(product.categoryLabel)}
                  </div>

                  <h2 class="product-title" style="margin-top: 0.22rem;">
                    ${escapeHTML(product.title)}
                  </h2>

                  <p class="product-desc" style="margin-top: 0.3rem;">
                    ${escapeHTML(product.description)}
                  </p>
                </div>
              </div>

              <div>
                <div class="product-price" style="margin-bottom: 0.6rem;">
                  ${window.SriCart.formatMoney(product.price)}
                </div>

                ${controls}
              </div>
            </article>
          `;
        })
        .join("");

      grid.querySelectorAll(".product-image").forEach((image) => {
        image.addEventListener(
          "error",
          () => {
            image.hidden = true;

            const trigger = image.closest("[data-image-zoom]");
            const fallback = trigger?.querySelector(".product-image-fallback");

            if (fallback) {
              fallback.hidden = false;
            }

            if (trigger) {
              trigger.removeAttribute("data-image-zoom");
              trigger.removeAttribute("data-image-title");
              trigger.removeAttribute("aria-pressed");
              trigger.setAttribute("aria-label", "Product image unavailable");
              trigger.disabled = true;
            }
          },
          { once: true },
        );
      });

      updateCartBar();
    }

    // One delegated listener handles all product quantity controls.
    grid.addEventListener("click", (event) => {
      const imageZoom = event.target.closest("[data-image-zoom]");

      if (
        imageZoom &&
        window.matchMedia("(hover: none), (pointer: coarse)").matches
      ) {
        const isZoomed = imageZoom.classList.toggle("is-zoomed");

        imageZoom.setAttribute("aria-pressed", String(isZoomed));
        return;
      }

      const add = event.target.closest("[data-add-id]");
      const increase = event.target.closest("[data-inc-id]");
      const decrease = event.target.closest("[data-dec-id]");

      if (add) {
        window.SriCart.setQuantity(add.dataset.addId, 1);
      } else if (increase) {
        window.SriCart.changeQuantity(increase.dataset.incId, 1);
      } else if (decrease) {
        window.SriCart.changeQuantity(decrease.dataset.decId, -1);
      } else {
        return;
      }

      renderProducts();
    });

    tabsRow.addEventListener("click", (event) => {
      const button = event.target.closest("[data-cat-id]");
      if (!button) return;

      state.category = button.dataset.catId;
      renderCategoryTabs();
      renderProducts();
    });

    searchInput.addEventListener("input", (event) => {
      state.query = event.target.value;
      renderProducts();
    });

    sortSelect.addEventListener("change", (event) => {
      state.sort = event.target.value;
      renderProducts();
    });

    renderSkeletons();

    // Load the actual database products, not the old hardcoded catalogue.
    window.SriCart.getProducts()
      .then((products) => {
        state.products = products;

        const categoryMap = new Map();

        products.forEach((product) => {
          if (!categoryMap.has(product.category)) {
            categoryMap.set(product.category, product.categoryLabel);
          }
        });

        state.categories = Array.from(categoryMap.entries()).map(
          ([id, label]) => ({ id, label }),
        );

        renderCategoryTabs();
        renderProducts();
      })
      .catch((error) => {
        console.error("Unable to load stationery catalogue:", error);

        grid.innerHTML = `
             <div class="empty-shop-state">
               Unable to load products. Please refresh the page.
             </div>
           `;
      });
  }

  /* ------------------------------------------------------------------------
     11. SERVICES CATALOG PAGE HYDRATION
     ------------------------------------------------------------------------ */
  function initServicesPage() {
    if (document.body.getAttribute("data-page") !== "services") return;

    const sp = CFG.servicesPage;
    const eyebrow = document.getElementById("services-page-eyebrow");
    const title = document.getElementById("services-page-title");
    const subtitle = document.getElementById("services-page-subtitle");
    const stack = document.getElementById("services-catalog-stack");

    if (!sp || !stack) return;

    if (eyebrow) eyebrow.textContent = sp.eyebrow;
    if (title) title.textContent = sp.title;
    if (subtitle) subtitle.textContent = sp.subtitle;

    const escapeHTML = (value) =>
      String(value ?? "").replace(
        /[&<>"']/g,
        (character) =>
          ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;",
          })[character],
      );

    stack.innerHTML = (sp.catalog || [])
      .map((srv, idx) => {
        const icon = /^[A-Za-z][A-Za-z0-9]*$/.test(srv.icon || "")
          ? srv.icon
          : "grid";

        const href =
          typeof srv.ctaHref === "string" && /^\/(?!\/)/.test(srv.ctaHref)
            ? srv.ctaHref
            : "/contact/";

        const highlights = Array.isArray(srv.highlights) ? srv.highlights : [];

        const asideCaption = srv.asideCaption || srv.turnaround || "";

        return `
             <article
               class="surface-card service-detail-card reveal-up"
               style="transition-delay: ${idx * 0.08}s;"
             >
               <div class="service-detail-main">
                 <div class="service-code-row">
                   <span class="service-code-pill">${escapeHTML(srv.code)}</span>
                   ${
                     asideCaption
                       ? `<span class="service-turnaround-badge">${escapeHTML(asideCaption)}</span>`
                       : ""
                   }
                 </div>

                 <h2 class="service-detail-title">${escapeHTML(srv.title)}</h2>
                 <p class="service-detail-summary">${escapeHTML(srv.summary)}</p>

                 <ul class="service-highlights-list">
                   ${highlights
                     .map(
                       (point) => `
                         <li>
                           <span data-icon="check" aria-hidden="true"></span>
                           <span>${escapeHTML(point)}</span>
                         </li>
                       `,
                     )
                     .join("")}
                 </ul>

                 <a href="${href}" class="btn-primary" data-ripple-white>
                   <span>${escapeHTML(srv.ctaLabel || "Get assistance")}</span>
                   <span class="btn-arrow" data-icon="arrowRight" aria-hidden="true"></span>
                 </a>
               </div>

               <div class="service-detail-aside">
                 <span data-icon="${icon}" aria-hidden="true"></span>
               </div>
             </article>
           `;
      })
      .join("");
  }

  /* ------------------------------------------------------------------------
     12. CONTACT PAGE & FORWARD-ZOOM MAILBOX WHATSAPP LAUNCH
     ------------------------------------------------------------------------ */
  function initContactPage() {
    if (document.body.getAttribute("data-page") !== "contact") return;

    const cCfg = CFG.contactPage;
    document.getElementById("contact-eyebrow").textContent = cCfg.eyebrow;
    document.getElementById("contact-title").textContent = cCfg.title;
    document.getElementById("contact-subtitle").textContent = cCfg.subtitle;
    document.getElementById("contact-name-label").textContent = cCfg.nameLabel;
    document
      .getElementById("contact-name-input")
      .setAttribute("placeholder", cCfg.namePlaceholder);
    document.getElementById("contact-message-label").textContent =
      cCfg.messageLabel;
    document
      .getElementById("contact-message-input")
      .setAttribute("placeholder", cCfg.messagePlaceholder);
    document.getElementById("contact-submit-label").textContent =
      cCfg.submitLabel;

    document.getElementById("sidebar-heading").textContent =
      cCfg.sidebar.heading;
    document.getElementById("sidebar-description").textContent =
      cCfg.sidebar.description;
    document.getElementById("sidebar-wa-title").textContent =
      cCfg.sidebar.directLabel;
    document.getElementById("sidebar-wa-number").textContent =
      CFG.contact.whatsappDisplay;
    document.getElementById("sidebar-response-note").textContent =
      CFG.contact.responseTimeNote;

    const directWaLink = document.getElementById("sidebar-direct-wa");
    if (directWaLink) {
      directWaLink.setAttribute(
        "href",
        `https://wa.me/${CFG.contact.whatsappNumber}?text=${encodeURIComponent(`Hello ${CFG.brand.name}, I would like to get in touch.`)}`,
      );
    }

    let selectedInquiry = cCfg.inquiryTypes[0].id;
    const inquiryGrid = document.getElementById("inquiry-type-grid");

    inquiryGrid.innerHTML = cCfg.inquiryTypes
      .map(
        (t, idx) => `
        <button
          type="button"
          class="inquiry-type-btn ${idx === 0 ? "is-active" : ""}"
          data-inquiry="${t.id}"
        >
          <span data-icon="${t.icon}"></span>
          <span>${t.label}</span>
        </button>
      `,
      )
      .join("");

    inquiryGrid.querySelectorAll(".inquiry-type-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        inquiryGrid
          .querySelectorAll(".inquiry-type-btn")
          .forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        selectedInquiry = btn.getAttribute("data-inquiry");
      });
    });

    const form = document.getElementById("contact-whatsapp-form");
    const nameInput = document.getElementById("contact-name-input");
    const signedInName = (form.dataset.customerName || "").trim();
    const msgInput = document.getElementById("contact-message-input");
    const launchBtn = document.getElementById("whatsapp-launch-btn");
    const flyingMailbox = document.getElementById("flying-mailbox");

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      if (launchBtn.classList.contains("is-launching")) return;

      const userName = signedInName || nameInput.value.trim();
      const userMsg = msgInput.value.trim();

      if (!userName || !userMsg) {
        window.showErrorToast("validation");
        return;
      }

      /* Phase 1: Soft ice-blue state + 3 bouncing dots wave */
      launchBtn.classList.add("is-launching", "is-dots");

      /* Phase 2: Hand-off — standalone mailbox glides to center */
      setTimeout(() => {
        launchBtn.classList.remove("is-dots");
        flyingMailbox.classList.add("is-gliding");

        /* Phase 3: Forward zoom out toward viewer + fade out */
        setTimeout(() => {
          flyingMailbox.classList.remove("is-gliding");
          flyingMailbox.classList.add("is-zooming");

          /* Phase 4: Open pre-filled WhatsApp tab & reset form cleanly */
          setTimeout(() => {
            const formatted = `Hello ${CFG.brand.name},\nInquiry Type: ${selectedInquiry}\nName: ${userName}\nDetails: ${userMsg}`;
            const waUrl = `https://wa.me/${CFG.contact.whatsappNumber}?text=${encodeURIComponent(formatted)}`;
            window.open(waUrl, "_blank", "noopener,noreferrer");

            launchBtn.classList.remove("is-launching", "is-dots");
            flyingMailbox.classList.remove("is-gliding", "is-zooming");
            if (!signedInName) {
              nameInput.value = "";
            }
            msgInput.value = "";
          }, 520);
        }, 360);
      }, 950);
    });
  }

  /* ------------------------------------------------------------------------
     13. BOOTSTRAP ALL MODULES ON DOM READY
     ------------------------------------------------------------------------ */
  document.addEventListener("DOMContentLoaded", () => {
    initPasswordToggle();

    if (!CFG) {
      hydrateIcons(document);
      initThemeAndPhi();
      return;
    }

    initSkeletonTransition();

    try {
      initNavbar();
      initFooter();
      initHomePage();
      initPrintPage();
      initShopPage();
      initServicesPage();
      initContactPage();
      initErrorToast();

      hydrateIcons(document);
      initThemeAndPhi();
      initScrollReveal();
    } catch (error) {
      console.error("SRI Printers initialization failed:", error);
    }
  });
})();
