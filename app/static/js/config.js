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
    copyrightNote: "Made for the neighborhood.",
  },

  goldenRatio: {
    phi: 1.618,
    majorPercent: "61.8%",
    minorPercent: "38.2%",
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

  // homeServices: [
  //   {
  //     title: "Stationery Essentials",
  //     description:
  //       "Find everyday academic and office stationery, from notebooks and pens to files and folders.",
  //     actionLabel: "Explore stationery",
  //     href: "/stationery/",
  //     icon: "store",
  //   },
  //   {
  //     title: "Online Form Assistance",
  //     description:
  //       "Get help with online applications, document preparation, scanning, and other digital services.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "grid",
  //   },
  //   {
  //     title: "Bulk Orders & Finishing",
  //     description:
  //       "Discuss bulk printing, custom finishing, lamination, and other special requirements.",
  //     actionLabel: "Contact us",
  //     href: "/contact/",
  //     icon: "chat",
  //   },
  //   {
  //     title: "Aadhaar Services",
  //     description:
  //       "Get guided assistance with Aadhaar enrolment, updates, and corrections.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "aadhaar",
  //   },
  //   {
  //     title: "PAN Card",
  //     description:
  //       "Get help with new PAN card applications, corrections, and reprint requests.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "pan",
  //   },
  //   {
  //     title: "Voter Card",
  //     description:
  //       "Get help with voter ID registration, corrections, and details updates.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "voter",
  //   },
  //   {
  //     title: "PVC Card",
  //     description:
  //       "Get durable PVC card prints for supported identity and document cards.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "pvc",
  //   },
  //   {
  //     title: "Lamination",
  //     description:
  //       "Protect important documents with pouch and roll lamination services.",
  //     actionLabel: "Laminate documents",
  //     href: "/contact/",
  //     icon: "lamination",
  //   },
  //   {
  //     title: "Driving Licence",
  //     description:
  //       "Get assistance with two-wheeler and four-wheeler driving licence applications and renewals.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "driving",
  //   },
  //   {
  //     title: "Insurance",
  //     description:
  //       "Get guidance and assistance for available insurance services.",
  //     actionLabel: "Ask about insurance",
  //     href: "/contact/",
  //     icon: "insurance",
  //   },
  //   {
  //     title: "ITR Filing",
  //     description: "Get step-by-step assistance with income tax return filing.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "itr",
  //   },
  //   {
  //     title: "Money Transfer",
  //     description:
  //       "Use the money transfer service available at the shop counter.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "money",
  //   },
  //   {
  //     title: "Canara Bank Account Opening",
  //     description: "Get guided assistance with Canara Bank account opening.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "bank",
  //   },
  //   {
  //     title: "Flight & Train Ticket Booking",
  //     description:
  //       "Get help with flight and train ticket booking, including Tatkal train tickets.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "ticket",
  //   },
  //   {
  //     title: "Aadhaar-Enabled Money Transfer",
  //     description:
  //       "Get assistance with Aadhaar-enabled money transfer at the shop counter.",
  //     actionLabel: "Get assistance",
  //     href: "/contact/",
  //     icon: "aadhaarMoney",
  //   },
  // ],

  hero: {
    headlineTop: "One place for all your",
    headlineHighlight: "everyday needs.",
    subtitle:
      "Fast document printing, curated stationery essentials, and guided online form assistance — crafted with care and ready when you are.",
    primaryCta: { label: "Explore services", href: "/services/" },
    secondaryCta: { label: "Talk to us", href: "/contact/" },
    showcase: {
      ads: [
        {
          image: "/static/images/ads/ad1.webp",
          alt: "PAN Card application assistance",
          title: "PAN Card",
          description: "Application, correction and reprint assistance.",
          href: "/services/",
        },
        {
          image: "/static/images/ads/ad2.webp",
          alt: "PVC card printing",
          title: "PVC Card",
          description: "Durable PVC card printing.",
          href: "/services/",
        },
        {
          image: "/static/images/ads/ad3.webp",
          alt: "Driving licence assistance",
          title: "Driving Licence",
          description: "Application and renewal assistance.",
          href: "/services/",
        },
        {
          image: "/static/images/ads/ad4.webp",
          alt: "Insurance assistance",
          title: "Insurance",
          description: "Policy assistance and online support.",
          href: "/services/",
        },
        {
          image: "/static/images/ads/ad5.webp",
          alt: "Money transfer service",
          title: "Money Transfer",
          description: "Convenient money transfer assistance.",
          href: "/services/",
        },
        {
          image: "/static/images/ads/ad6.webp",
          alt: "Voter card assistance",
          title: "Voter Card",
          description: "Application and correction assistance.",
          href: "/services/",
        },
        {
          image: "/static/images/ads/ad7.webp",
          alt: "Scholarship application assistance",
          title: "Scholarship Application",
          description: "Online application and document assistance.",
          href: "/services/",
        },
      ],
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
