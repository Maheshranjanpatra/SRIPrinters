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
    copyrightYear: "2026",
    copyrightNote: "Made for the neighborhood.",
  },

  goldenRatio: {
    phi: 1.618,
    majorPercent: "61.8%",
    minorPercent: "38.2%",
  },

  contact: {
    ...window.PUBLIC_CONTACT_CONFIG,
    responseTimeNote:
      "Typical response time is under 15 minutes during business hours (Mon - Sat, 8:30 AM - 9:00 PM).",
  },

  navigation: [
    { id: "home", label: "Home", href: "/", icon: "home" },
    { id: "print", label: "Print", href: "/print/", icon: "printer" },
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

  homeServices: [
    {
      title: "Digital & Colour Printing",
      description: "Print documents, assignments, projects, and presentations with convenient online ordering.",
      actionLabel: "Start printing",
      href: "/print/",
      icon: "printer",
    },
    {
      title: "Stationery Essentials",
      description: "Find everyday academic and office stationery, from notebooks and pens to files and folders.",
      actionLabel: "Explore stationery",
      href: "/stationery/",
      icon: "store",
    },
    {
      title: "Online Form Assistance",
      description: "Get help with online applications, document preparation, scanning, and other digital services.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "grid",
    },
    {
      title: "Bulk Orders & Finishing",
      description: "Discuss bulk printing, custom finishing, lamination, and other special requirements.",
      actionLabel: "Contact us",
      href: "/contact/",
      icon: "chat",
    },
    {
      title: "Aadhaar Services",
      description: "Get guided assistance with Aadhaar enrolment, updates, and corrections.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "aadhaar",
    },
    {
      title: "PAN Card",
      description: "Get help with new PAN card applications, corrections, and reprint requests.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "pan",
    },
    {
      title: "Voter Card",
      description: "Get help with voter ID registration, corrections, and details updates.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "voter",
    },
    {
      title: "PVC Card",
      description: "Get durable PVC card prints for supported identity and document cards.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "pvc",
    },
    {
      title: "Lamination",
      description: "Protect important documents with pouch and roll lamination services.",
      actionLabel: "Laminate documents",
      href: "/contact/",
      icon: "lamination",
    },
    {
      title: "Driving Licence",
      description: "Get assistance with two-wheeler and four-wheeler driving licence applications and renewals.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "driving",
    },
    {
      title: "Insurance",
      description: "Get guidance and assistance for available insurance services.",
      actionLabel: "Ask about insurance",
      href: "/contact/",
      icon: "insurance",
    },
    {
      title: "ITR Filing",
      description: "Get step-by-step assistance with income tax return filing.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "itr",
    },
    {
      title: "Money Transfer",
      description: "Use the money transfer service available at the shop counter.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "money",
    },
    {
      title: "Canara Bank Account Opening",
      description: "Get guided assistance with Canara Bank account opening.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "bank",
    },
    {
      title: "Flight & Train Ticket Booking",
      description: "Get help with flight and train ticket booking, including Tatkal train tickets.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "ticket",
    },
    {
      title: "Aadhaar-Enabled Money Transfer",
      description: "Get assistance with Aadhaar-enabled money transfer at the shop counter.",
      actionLabel: "Get assistance",
      href: "/contact/",
      icon: "aadhaarMoney",
    },
  ],

  hero: {
    headlineTop: "One place for all your",
    headlineHighlight: "everyday needs.",
    subtitle:
      "Fast document printing, curated stationery essentials, and guided online form assistance — crafted with care and ready when you are.",
    primaryCta: { label: "Explore services", href: "/services/" },
    secondaryCta: { label: "Talk to us", href: "/contact/" },
    showcase: {
      adSlots: {
        primary: [
          // AD FORMAT LIKE THIS
          // {
          //   image: "/static/images/ads/ad-01.webp",
          //   alt: "Special printing offer",
          //   title: "Special Printing Offer",
          //   description: "Quality printing at affordable prices.",
          //   href: "/print/",
          // },
          // {
          //   image: "/static/images/ads/ad-02.webp",
          //   alt: "Stationery collection",
          //   title: "Stationery Essentials",
          //   description: "Explore our stationery collection.",
          //   href: "/stationery/",
          // },
        ],
        upper: [],
        lower: [],
        smallest: [],
      },
    },
  },

  servicesSection: {
    eyebrow: "WHAT WE OFFER",
    title: "Everything you need, in one place.",
    items: [
      {
        number: "01",
        title: "Digital & Colour Printing",
        description:
          "Print documents, assignments, projects, and presentations with convenient online ordering.",
        actionLabel: "Start printing",
        href: "/print/",
        icon: "printer",
      },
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

  servicesSection: {
    eyebrow: "WHAT WE OFFER",
    title: "Everything you need, in one place.",
    items: [
      {
        number: "01",
        title: "Digital & Colour Printing",
        description:
          "Print documents, assignments, projects, and presentations with convenient online ordering.",
        actionLabel: "Start printing",
        href: "/print/",
        icon: "printer",
      },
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

  print: {
    eyebrow: "PRINT",
    title: "Upload and print.",
    subtitle:
      "Upload your document, choose your preferred print options, and watch the price update live — same-day delivery available.",
    acceptedExtensions: window.PUBLIC_CONTACT_CONFIG.allowedPrintExtensions,
    maxFileSizeMB: Number(window.PUBLIC_CONTACT_CONFIG.maxPrintFileSizeMB),
    maxCopies: Number(window.PUBLIC_CONTACT_CONFIG.maxPrintCopies),
    deliveryNote: "Same-day delivery available",
    pricing: {
      currencySymbol: window.PUBLIC_CONTACT_CONFIG.currencySymbol,
      bwPerPage: Number(window.PUBLIC_CONTACT_CONFIG.printBwPrice),
      colorPerPage: Number(window.PUBLIC_CONTACT_CONFIG.printColorPrice),
    },
    steps: [
      {
        step: "01",
        title: "Upload your file",
        description:
          "Drag and drop your PDF, Word document, presentation, spreadsheet, or image securely from any device.",
      },
      {
        step: "02",
        title: "Pick your options",
        description:
          "Choose specific pages, black-and-white or colour ink, single or double-sided layout, and exact copy count.",
      },
      {
        step: "03",
        title: "Pay and collect",
        description:
          "Confirm your transparent live total, complete payment smoothly, and pick up or receive same-day local delivery.",
      },
    ],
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
    products: [
      {
        id: "prod-a4-ream",
        category: "paper",
        categoryLabel: "PAPER",
        title: "75 GSM A4 Copier Paper Ream",
        description:
          "500 bright white jam-free sheets engineered for crisp double-sided laser and inkjet printing.",
        price: 310,
        icon: "document",
      },
      {
        id: "prod-gel-pack",
        category: "pens",
        categoryLabel: "PENS & PENCILS",
        title: "Precision 0.5mm Gel Pen Set",
        description:
          "Pack of 5 waterproof archival blue and black needle-tip pens with cushioned grip.",
        price: 85,
        icon: "pen",
      },
      {
        id: "prod-ring-binder",
        category: "files",
        categoryLabel: "FILES & FOLDERS",
        title: "A4 Frosted Poly Ring Binder",
        description:
          "Durable matte translucent 2-D ring folder with spine label slot for project reports.",
        price: 120,
        icon: "folder",
      },
      {
        id: "prod-sticky-notes",
        category: "desk",
        categoryLabel: "DESK ESSENTIALS",
        title: "Pastel Index Tab & Note Cube",
        description:
          "400 repositionable smooth-writing sheets and page markers for quick textbook indexing.",
        price: 75,
        icon: "desk",
      },
      {
        id: "prod-spiral-pad",
        category: "paper",
        categoryLabel: "PAPER",
        title: "Golden Ratio Ruled Spiral Notebook",
        description:
          "180 perforated 80 GSM cream-white pages with lay-flat twin-wire binding and hard cover.",
        price: 140,
        icon: "document",
      },
      {
        id: "prod-mech-pencil",
        category: "pens",
        categoryLabel: "PENS & PENCILS",
        title: "Drafting Mechanical Pencil 0.7mm",
        description:
          "Balanced knurled metal barrel with HB polymer lead refills and built-in precision eraser.",
        price: 95,
        icon: "pen",
      },
      {
        id: "prod-expanding-file",
        category: "files",
        categoryLabel: "FILES & FOLDERS",
        title: "12-Pocket Expanding Document File",
        description:
          "Accordion organizer with colour-coded tabs and elastic closure for certificates and bills.",
        price: 195,
        icon: "folder",
      },
      {
        id: "prod-desk-organizer",
        category: "desk",
        categoryLabel: "DESK ESSENTIALS",
        title: "Compact Steel Stapler & Pin Kit",
        description:
          "All-metal smooth-action desktop stapler bundled with 1,000 rust-resistant No. 10 staples.",
        price: 160,
        icon: "desk",
      },
    ],
  },

  servicesPage: {
    eyebrow: "SERVICES",
    title: "Crafted for daily clarity.",
    subtitle:
      "Every service at SRI Printers is structured around speed, transparent pricing, and personal care.",
    catalog: [
      {
        code: "01",
        title: "High-Speed Digital & Colour Printing",
        summary:
          "From single-page urgent resumes to 300-page bound dissertations, printed on calibrated high-opacity paper.",
        highlights: [
          "Instant online upload with live per-page pricing",
          "75 GSM, 100 GSM, and 300 GSM art card stock",
          "Spiral, soft-cover thermal, and hard-case binding",
        ],
        turnaround: "Ready in 15 - 30 mins",
        ctaLabel: "Start print order",
        ctaHref: "/print/",
        icon: "printer",
      },
      {
        code: "02",
        title: "Curated Academic & Office Stationery",
        summary:
          "Stock up on tested notebooks, archival pens, presentation folders, and desk hardware without retail clutter.",
        highlights: [
          "Bulk student and office supply packs",
          "Pre-assembled exam and lab record kits",
          "Same-day neighborhood doorstep delivery",
        ],
        turnaround: "In-stock daily",
        ctaLabel: "Explore stationery",
        ctaHref: "/stationery/",
        icon: "store",
      },
      {
        code: "03",
        title: "Online Form & Portal Assistance",
        summary:
          "Hands-on help with university admissions, scholarship portals, document resizing, scanning, and digital signatures.",
        highlights: [
          "High-DPI flatbed scanning & PDF compression",
          "Exact photo and signature dimension formatting",
          "Step-by-step form verification before submission",
        ],
        turnaround: "Walk-in or WhatsApp",
        ctaLabel: "Request assistance",
        ctaHref: "/contact/",
        icon: "grid",
      },
      {
        code: "04",
        title: "Bulk Orders & Custom Finishing",
        summary:
          "Event flyers, certificates, laminated ID cards, and custom batch printing tailored for colleges and local businesses.",
        highlights: [
          "Dedicated WhatsApp coordinator for batch proofs",
          "Matte and gloss pouch/roll lamination",
          "Priority bulk pricing tiers",
        ],
        turnaround: "Same-day turnaround",
        ctaLabel: "Request bulk quote",
        ctaHref: "/contact/",
        icon: "chat",
      },
    ],
  },

  contactPage: {
    eyebrow: "CONTACT US",
    title: "How can we help you today?",
    subtitle:
      "Select an inquiry type, share a few details, and launch a pre-filled WhatsApp message straight to our desk.",
    inquiryTypes: [
      { id: "Bulk Order", label: "Bulk Order", icon: "store" },
      { id: "Complaint", label: "Complaint", icon: "alert" },
      { id: "Other Inquiry", label: "Other Inquiry", icon: "chat" },
    ],
    nameLabel: "Your Name",
    namePlaceholder: "Enter your full name",
    messageLabel: "Message Details",
    messagePlaceholder:
      "Tell us about your print job, bulk stationery list, or question...",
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
    payment: {
      title: "Payment failed",
      message:
        "We could not complete your payment right now. Please try again or choose another payment method.",
    },
    upload: {
      title: "Upload failed",
      message:
        "Please check that your file matches one of the accepted formats and stays within the size limit.",
    },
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
