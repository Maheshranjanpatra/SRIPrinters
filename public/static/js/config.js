/* ==========================================================================
   SRI Printers - Centralized Configuration (Single Source of Truth)
   Rule: Zero hardcoded values in templates; zero emojis anywhere.
   ========================================================================== */

window.SITE_CONFIG = {
  brand: {
    name: window.PUBLIC_CONTACT_CONFIG.shopName || "SRI Printers",
    accentDot: ".",
    eyebrow: "YOUR EVERYDAY CONVENIENCE HUB",
    tagline: window.PUBLIC_CONTACT_CONFIG.shopTagline ?? "",
    copyrightYear: String(new Date().getFullYear()),
    copyrightNote: window.PUBLIC_CONTACT_CONFIG.footerText || "Made for the neighborhood.",
  },

  contact: {
    ...window.PUBLIC_CONTACT_CONFIG,
  },

  navigation: [
    { id: "home", label: "Home", href: "/", icon: "home" },
    { id: "shop", label: "Shop", href: "/stationery/", icon: "store" },
    { id: "services", label: "Services", href: "/services/", icon: "grid" },
    { id: "contact", label: "Contact", href: "/contact/", icon: "mail" },
  ],

  legalLinks: [
    { label: "Privacy", href: "/privacy/" },
    { label: "Terms", href: "/terms/" },
  ],

  trustBadges: [
    { label: "Simple & convenient", icon: "check", tone: "blue" },
    { label: "Helpful support", icon: "chat", tone: "mint" },
  ],


  hero: {
    headlineTop: window.PUBLIC_CONTACT_CONFIG.heroTitle || "One place for all your",
    headlineHighlight: "",
    subtitle: window.PUBLIC_CONTACT_CONFIG.heroSubtitle || "Fast document printing, curated stationery essentials, and guided online form assistance.",
    primaryCta: { label: "Explore services", href: "/services/" },
    secondaryCta: { label: "Talk to us", href: "/contact/" },
    showcase: {
      ads: Array.isArray(window.HOME_BANNERS) ? window.HOME_BANNERS : [],
    },
  },

  servicesSection: {
    eyebrow: "WHAT WE OFFER",
    title: "Everything you need, in one place.",
    items: [
      {
        number: "02",
        title: "Stationery Essentials",
        description:
          "Find everyday academic and office stationery, from notebooks and pens to files and folders.",
        actionLabel: "Explore stationery",
        href: "/stationery/",
        icon: "store",
      },
      {
        number: "03",
        title: "Online Form Assistance",
        description:
          "Get help with online applications, document preparation, scanning, and other digital services.",
        actionLabel: "Get assistance",
        href: "/contact/",
        icon: "grid",
      },
      {
        number: "04",
        title: "Bulk Orders & Finishing",
        description:
          "Discuss bulk printing, custom finishing, lamination, and other special requirements.",
        actionLabel: "Contact us",
        href: "/contact/",
        icon: "chat",
      },
    ],
  },

  ctaBanner: {
    title: "Need something printed or prepared?",
    subtitle:
      "Tell us what you need. We are here to make your everyday tasks easier.",
    buttonLabel: "Get in touch",
    buttonHref: "/contact/",
  },

  shop: {
    eyebrow: "SHOP",
    title: "Everyday essentials.",
    searchPlaceholder: "Search for paper, pens, folders, or desk essentials...",
    categories: [
      { id: "all", label: "All Items" },
      { id: "paper", label: "Paper" },
      { id: "pens", label: "Pens & Pencils" },
      { id: "files", label: "Files & Folders" },
      { id: "desk", label: "Desk Essentials" },
    ],
    sortOptions: [
      { id: "featured", label: "Sort: Featured" },
      { id: "price-asc", label: "Price: Low to High" },
      { id: "price-desc", label: "Price: High to Low" },
      { id: "name-asc", label: "Name: A to Z" },
    ],
    currencySymbol: "Rs. ",
  },

  servicesPage: {
    eyebrow: "OUR SERVICES",
    title: "Everyday services, made simpler.",
    subtitle:
      "Explore printing, stationery, document assistance, banking support, and other useful services available at SRI Printers.",
  },

  contactPage: {
    eyebrow: "CONTACT US",
    title: "How can we help you today?",
    subtitle:
      "Select an inquiry type, share a few details, and launch a pre-filled WhatsApp message straight to our desk.",
    inquiryTypes: [
      { id: "Bulk Order", label: "Bulk Order", icon: "store" },
      { id: "Service Enquiry", label: "Service Enquiry", icon: "chat" },
      { id: "Complaint", label: "Complaint", icon: "alert" },
      { id: "Other Inquiry", label: "Other Inquiry", icon: "chat" },
    ],
    nameLabel: "Your Name",
    namePlaceholder: "Enter your full name",
    messageLabel: "Message Details",
    messagePlaceholder:
      "Tell us about your inquiry, bulk stationery list, or question...",
    submitLabel: "Send via WhatsApp",
    sidebar: {
      heading: "We are here to help",
      description:
        "When you click send, WhatsApp will open in a new tab with your inquiry neatly formatted so our team can reply right away.",
      directLabel: "Chat directly on WhatsApp",
      directSub: "Instant desk support",
    },
  },

  errors: {
    validation: {
      title: "Missing details",
      message:
        "Please enter both your name and message details before sending via WhatsApp.",
    },
    network: {
      title: "Connection lost",
      message:
        "It looks like your connection dropped. Please check your internet and try again.",
    },
    default: {
      title: "Error occurred",
      message:
        "Something unexpected happened on our end. Please try again in a moment.",
    },
  },
};
