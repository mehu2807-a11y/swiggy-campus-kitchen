/* ==========================================================================
   Swiggy Campus Kitchen (Mess++) — Multi-College Pincode Seed Data
   One dedicated Campus Kitchen Store per College / Pincode.
   Demo/Prototype state persisted locally in browser localStorage.
   ========================================================================== */

window.CAMPUS_SEED = {
  // NOTE: Client-side credentials below are strictly for local prototype demonstration.
  // Replace with server-side authentication before accepting real orders or payments.
  adminAuth: {
    phone: "9699977086",
    pass: "admin",
    name: "Campus Kitchen Admin"
  },

  settings: {
    defaultPincode: "400076",
    cutoffTimeLabel: "3:00 PM",
    pickupWindowLabel: "8:00 PM – 8:45 PM",
    batchMin: 34,
    batchTripCap: 60,
    tripCost: 180,
    pickupStaffCost: 120,
    variableCostPerPortion: 3,
    defaultKitchenPayout: 47,
    cutoffHoursFromNow: 2.25
  },

  // One Campus Store per College, mapped strictly by serviceable 6-digit pincode(s)
  stores: [
    {
      id: "iit-bombay",
      collegeName: "IIT Bombay · Powai",
      shortName: "IIT Bombay",
      city: "Mumbai",
      pincodes: ["400076", "400072"],
      kitchenName: "SpiceCraft Kitchen",
      cutoffTime: "3:00 PM",
      pickupWindow: "8:00 PM – 8:45 PM",
      status: "Active",
      batchMin: 34,
      batchTripCap: 60,
      messMenu: [
        { name: "Steamed Basmati Rice", keep: true },
        { name: "3 Phulka Rotis", keep: true },
        { name: "Yellow Dal Tadka", keep: true },
        { name: "Lauki Sabzi", keep: false }
      ],
      pickupPoints: [
        { id: "iitb-h5", name: "Hostel 5 & 6 Gate", window: "8:00 PM – 8:30 PM", staff: "Desk #1 · Rahul" },
        { id: "iitb-h10", name: "Hostel 10 Lobby", window: "8:05 PM – 8:35 PM", staff: "Desk #2 · Sneha" },
        { id: "iitb-h15", name: "Hostel 15–16 Courtyard", window: "8:00 PM – 8:40 PM", staff: "Desk #3 · Ananya" },
        { id: "iitb-lib", name: "Central Library Canopy", window: "8:10 PM – 8:45 PM", staff: "Desk #4 · Vikram" }
      ],
      availableItemIds: ["paneer-butter", "dal-makhani", "kadhai-paneer", "amritsari-chole", "raita-gulab", "paneer-dal-duo"],
      batchCounts: {
        "paneer-butter": 48,
        "dal-makhani": 38,
        "kadhai-paneer": 27,
        "amritsari-chole": 31,
        "raita-gulab": 22,
        "paneer-dal-duo": 19
      }
    },
    {
      id: "iit-delhi",
      collegeName: "IIT Delhi · Hauz Khas",
      shortName: "IIT Delhi",
      city: "New Delhi",
      pincodes: ["110016"],
      kitchenName: "North Block Rasoi",
      cutoffTime: "3:30 PM",
      pickupWindow: "8:15 PM – 9:00 PM",
      status: "Active",
      batchMin: 30,
      batchTripCap: 60,
      messMenu: [
        { name: "Jeera Rice", keep: true },
        { name: "Tawa Roti", keep: true },
        { name: "Mix Dal", keep: true },
        { name: "Tinda Masala", keep: false }
      ],
      pickupPoints: [
        { id: "iitd-kailash", name: "Kailash Hostel Porch", window: "8:15 PM – 8:45 PM", staff: "Desk #1 · Priya" },
        { id: "iitd-nilgiri", name: "Nilgiri Gate", window: "8:20 PM – 8:50 PM", staff: "Desk #2 · Karan" },
        { id: "iitd-sac", name: "SAC Circle Canopy", window: "8:25 PM – 9:00 PM", staff: "Desk #3 · Mohit" }
      ],
      // Only 4 items available at this pincode (demonstrates strict store-level catalog filtering!)
      availableItemIds: ["dal-makhani", "kadhai-paneer", "amritsari-chole", "raita-gulab"],
      batchCounts: {
        "dal-makhani": 44,
        "kadhai-paneer": 36,
        "amritsari-chole": 29,
        "raita-gulab": 24
      }
    },
    {
      id: "iisc-blr",
      collegeName: "IISc Bengaluru · Malleshwaram",
      shortName: "IISc Bengaluru",
      city: "Bengaluru",
      pincodes: ["560012"],
      kitchenName: "SpiceRoute Campus Kitchen",
      cutoffTime: "2:45 PM",
      pickupWindow: "7:45 PM – 8:30 PM",
      status: "Active",
      batchMin: 28,
      batchTripCap: 55,
      messMenu: [
        { name: "Steamed Rice & Sambar", keep: true },
        { name: "2 Chapatis", keep: true },
        { name: "Plain Curd", keep: true },
        { name: "Cabbage Poriyal", keep: false }
      ],
      pickupPoints: [
        { id: "iisc-a", name: "A-Mess Courtyard", window: "7:45 PM – 8:15 PM", staff: "Desk #1 · Arjun" },
        { id: "iisc-e", name: "E-Block Hostel Desk", window: "7:50 PM – 8:20 PM", staff: "Desk #2 · Kavya" },
        { id: "iisc-gym", name: "Gymkhana Pickup Point", window: "7:55 PM – 8:30 PM", staff: "Desk #3 · Nikhil" }
      ],
      availableItemIds: ["paneer-butter", "dal-makhani", "raita-gulab", "paneer-dal-duo"],
      batchCounts: {
        "paneer-butter": 33,
        "dal-makhani": 26,
        "raita-gulab": 28,
        "paneer-dal-duo": 17
      }
    },
    {
      id: "iit-madras",
      collegeName: "IIT Madras · Guindy",
      shortName: "IIT Madras",
      city: "Chennai",
      pincodes: ["600036"],
      kitchenName: "Adyar Homely Meals",
      cutoffTime: "3:00 PM",
      pickupWindow: "8:00 PM – 8:40 PM",
      status: "Active",
      batchMin: 25,
      batchTripCap: 60,
      messMenu: [
        { name: "Steamed Ponni Rice", keep: true },
        { name: "Chapati & Rasam", keep: true },
        { name: "Curd Bowl", keep: true },
        { name: "Bottle Gourd Kootu", keep: false }
      ],
      pickupPoints: [
        { id: "iitm-cauvery", name: "Cauvery Hostel Gate", window: "8:00 PM – 8:30 PM", staff: "Desk #1 · Surya" },
        { id: "iitm-sharavati", name: "Sharavati Desk", window: "8:05 PM – 8:35 PM", staff: "Desk #2 · Divya" },
        { id: "iitm-himalaya", name: "Himalaya Food Court Edge", window: "8:10 PM – 8:40 PM", staff: "Desk #3 · Karthik" }
      ],
      availableItemIds: ["amritsari-chole", "dal-makhani", "raita-gulab"],
      batchCounts: {
        "amritsari-chole": 34,
        "dal-makhani": 21,
        "raita-gulab": 25
      }
    },
    {
      id: "sppu-pune",
      collegeName: "SPPU Pune University",
      shortName: "Pune Univ.",
      city: "Pune",
      pincodes: ["411007"],
      kitchenName: "Deccan Tiffin Co.",
      cutoffTime: "3:15 PM",
      pickupWindow: "8:00 PM – 8:45 PM",
      status: "Active",
      batchMin: 30,
      batchTripCap: 60,
      messMenu: [
        { name: "Indrayani Rice", keep: true },
        { name: "3 Chapati", keep: true },
        { name: "Varan Dal", keep: true },
        { name: "Dodka Bhaji", keep: false }
      ],
      pickupPoints: [
        { id: "sppu-b1", name: "Refectory Hall Gate", window: "8:00 PM – 8:30 PM", staff: "Desk #1 · Omkar" },
        { id: "sppu-g1", name: "Ladies Hostel #2 Gate", window: "8:05 PM – 8:35 PM", staff: "Desk #2 · Tanvi" },
        { id: "sppu-main", name: "Jayakar Library Lawn", window: "8:10 PM – 8:45 PM", staff: "Desk #3 · Siddharth" }
      ],
      availableItemIds: ["paneer-butter", "kadhai-paneer", "amritsari-chole", "raita-gulab"],
      batchCounts: {
        "paneer-butter": 41,
        "kadhai-paneer": 25,
        "amritsari-chole": 29,
        "raita-gulab": 18
      }
    }
  ],

  // Master catalog of dishes; visibility is controlled per college store / pincode!
  menuItems: [
    {
      id: "paneer-butter",
      name: "Paneer Butter Masala",
      portion: "150 g",
      price: 59,
      regularPrice: 189,
      kitchenPayout: 47,
      rating: 4.8,
      reviews: 142,
      category: ["bestseller", "protein"],
      tag: "BESTSELLER",
      tagHot: true,
      desc: "Soft golden malai paneer cubes simmered in rich tomato-cashew butter gravy with a swirl of cream. Built to upgrade plain mess rice & rotis.",
      ingredients: "Paneer, tomato, butter, cashew paste, cream, Kashmiri chili, garam masala",
      allergens: "Dairy, Tree Nuts (cashew)",
      protein: "14 g",
      calories: "310 kcal",
      image: "assets/paneer.jpg",
      batchBooked: 48,
      batchMin: 34,
      batchCap: 60,
      available: true
    },
    {
      id: "dal-makhani",
      name: "Slow-Cooked Dal Makhani",
      portion: "150 g",
      price: 39,
      regularPrice: 149,
      kitchenPayout: 30,
      rating: 4.7,
      reviews: 118,
      category: ["bestseller", "under49"],
      tag: "VALUE PICK",
      tagHot: true,
      desc: "12-hour simmered black urad lentils finished with cultured butter and mild cream. Replaces watery hostel dal effortlessly.",
      ingredients: "Black urad dal, rajma, tomato puree, butter, cream, ginger-garlic, kasuri methi",
      allergens: "Dairy",
      protein: "9 g",
      calories: "245 kcal",
      image: "assets/dal-makhani.jpg",
      batchBooked: 38,
      batchMin: 30,
      batchCap: 60,
      available: true
    },
    {
      id: "kadhai-paneer",
      name: "Smoky Kadhai Paneer",
      portion: "150 g",
      price: 59,
      regularPrice: 199,
      kitchenPayout: 47,
      rating: 4.6,
      reviews: 89,
      category: ["protein"],
      tag: "SPICY FAVORITE",
      tagHot: false,
      desc: "Char-tossed paneer with crunchy bell peppers, onion petals and freshly pounded coriander-red chili kadhai masala.",
      ingredients: "Paneer, capsicum, onion, tomato, whole coriander, black pepper, cream",
      allergens: "Dairy",
      protein: "14 g",
      calories: "285 kcal",
      image: "assets/kadhai-paneer.jpg",
      batchBooked: 27,
      batchMin: 30,
      batchCap: 60,
      available: true
    },
    {
      id: "amritsari-chole",
      name: "Amritsari Chole Masala",
      portion: "150 g",
      price: 45,
      regularPrice: 139,
      kitchenPayout: 34,
      rating: 4.7,
      reviews: 76,
      category: ["protein", "under49"],
      tag: "HIGH PROTEIN",
      tagHot: false,
      desc: "Tangy, spiced Punjabi chickpeas cooked dark with roasted anardana, ginger juliennes and fresh coriander.",
      ingredients: "Kabuli chana, onion, tomato, tea infusion, anardana, ginger, green chili",
      allergens: "None declared",
      protein: "11 g",
      calories: "230 kcal",
      image: "assets/chole.jpg",
      batchBooked: 31,
      batchMin: 25,
      batchCap: 60,
      available: true
    },
    {
      id: "raita-gulab",
      name: "Boondi Raita + Gulab Jamun",
      portion: "Combo",
      price: 35,
      regularPrice: 110,
      kitchenPayout: 26,
      rating: 4.9,
      reviews: 95,
      category: ["combo", "under49"],
      tag: "SWEET PAIRING",
      tagHot: false,
      desc: "Chilled roasted-cumin boondi raita paired with 1 warm golden gulab jamun soaked in cardamom syrup. Ideal dinner finisher.",
      ingredients: "Curd, besan boondi, roasted cumin, milk solids, sugar, cardamom syrup",
      allergens: "Dairy, Gluten",
      protein: "5 g",
      calories: "260 kcal",
      image: "assets/raita-gulab.jpg",
      batchBooked: 22,
      batchMin: 20,
      batchCap: 60,
      available: true
    },
    {
      id: "paneer-dal-duo",
      name: "Mess++ Power Duo",
      portion: "300 g",
      price: 89,
      regularPrice: 279,
      kitchenPayout: 72,
      rating: 4.9,
      reviews: 64,
      category: ["bestseller", "protein", "combo"],
      tag: "SAVE ₹9",
      tagHot: true,
      desc: "Both stars in one sealed tray: 150 g Paneer Butter Masala + 150 g Dal Makhani. Complete upgrade for hostel dinner or sharing.",
      ingredients: "Includes Paneer Butter Masala (150 g) & Dal Makhani (150 g)",
      allergens: "Dairy, Tree Nuts (cashew)",
      protein: "23 g",
      calories: "555 kcal",
      image: "assets/hero-plate.jpg",
      batchBooked: 19,
      batchMin: 15,
      batchCap: 40,
      available: true
    }
  ],

  users: [
    {
      role: "customer",
      name: "Aarav Sharma",
      phone: "9810012345",
      pass: "student123",
      hostel: "Hostel 5",
      room: "A-204",
      pincode: "400076"
    },
    {
      role: "restaurant",
      name: "SpiceCraft Kitchen",
      email: "kitchen@spicecraft.in",
      phone: "9876543210",
      pass: "kitchen123",
      kitchenId: "spicecraft",
      storeId: "iit-bombay"
    },
    {
      role: "restaurant",
      name: "North Block Rasoi",
      email: "kitchen@northblock.in",
      phone: "9876500016",
      pass: "delhi123",
      kitchenId: "north-block",
      storeId: "iit-delhi"
    }
  ],

  orders: [
    {
      id: "CK-4821",
      storeId: "iit-bombay",
      pincode: "400076",
      customerName: "Aarav Sharma",
      customerPhone: "9810012345",
      pickupId: "iitb-h5",
      pickupName: "Hostel 5 & 6 Gate",
      room: "A-204",
      items: [{ id: "paneer-butter", name: "Paneer Butter Masala", qty: 1, price: 59 }],
      total: 59,
      paymentMethod: "UPI (GPay / PhonePe)",
      paymentStatus: "Simulated Paid",
      status: "Ready",
      createdAt: "2026-12-22T12:15:00.000Z",
      collectedAt: null
    },
    {
      id: "CK-4819",
      storeId: "iit-bombay",
      pincode: "400076",
      customerName: "Meera Joshi",
      customerPhone: "9820011223",
      pickupId: "iitb-h15",
      pickupName: "Hostel 15–16 Courtyard",
      room: "G-112",
      items: [
        { id: "paneer-butter", name: "Paneer Butter Masala", qty: 1, price: 59 },
        { id: "raita-gulab", name: "Boondi Raita + Gulab Jamun", qty: 1, price: 35 }
      ],
      total: 94,
      paymentMethod: "UPI (GPay / PhonePe)",
      paymentStatus: "Simulated Paid",
      status: "Preparing",
      createdAt: "2026-12-22T12:04:00.000Z",
      collectedAt: null
    },
    {
      id: "CK-4815",
      storeId: "iit-delhi",
      pincode: "110016",
      customerName: "Rohan Verma",
      customerPhone: "9830044556",
      pickupId: "iitd-nilgiri",
      pickupName: "Nilgiri Gate",
      room: "B-309",
      items: [{ id: "dal-makhani", name: "Slow-Cooked Dal Makhani", qty: 2, price: 39 }],
      total: 78,
      paymentMethod: "Campus Wallet",
      paymentStatus: "Simulated Paid",
      status: "Confirmed",
      createdAt: "2026-12-22T11:48:00.000Z",
      collectedAt: null
    },
    {
      id: "CK-4812",
      storeId: "iisc-blr",
      pincode: "560012",
      customerName: "Kabir Singh",
      customerPhone: "9840077889",
      pickupId: "iisc-a",
      pickupName: "A-Mess Courtyard",
      room: "A-118",
      items: [{ id: "paneer-dal-duo", name: "Mess++ Power Duo", qty: 1, price: 89 }],
      total: 89,
      paymentMethod: "UPI (GPay / PhonePe)",
      paymentStatus: "Simulated Paid",
      status: "Collected",
      createdAt: "2026-12-22T11:10:00.000Z",
      collectedAt: "2026-12-22T14:35:00.000Z"
    },
    {
      id: "CK-4808",
      storeId: "iit-madras",
      pincode: "600036",
      customerName: "Divya Menon",
      customerPhone: "9850099001",
      pickupId: "iitm-cauvery",
      pickupName: "Cauvery Hostel Gate",
      room: "C-215",
      items: [{ id: "amritsari-chole", name: "Amritsari Chole Masala", qty: 1, price: 45 }],
      total: 45,
      paymentMethod: "Pay at Pickup",
      paymentStatus: "Pending Pickup",
      status: "Reserved",
      createdAt: "2026-12-22T10:55:00.000Z",
      collectedAt: null
    }
  ],

  quotes: [
    {
      id: "QT-101",
      storeId: "iit-bombay",
      kitchenName: "SpiceCraft Kitchen",
      itemName: "Paneer Butter Masala (150 g)",
      rate30: 51,
      rate60: 47,
      rate100: 43,
      packagingIncluded: true,
      maxCapacity: 120,
      cutoff: "3:00 PM",
      status: "Approved",
      submittedAt: "2026-12-21"
    },
    {
      id: "QT-102",
      storeId: "iit-delhi",
      kitchenName: "North Block Rasoi",
      itemName: "Slow-Cooked Dal Makhani (150 g)",
      rate30: 33,
      rate60: 30,
      rate100: 27,
      packagingIncluded: true,
      maxCapacity: 140,
      cutoff: "3:30 PM",
      status: "Approved",
      submittedAt: "2026-12-21"
    },
    {
      id: "QT-103",
      storeId: "iit-bombay",
      kitchenName: "Annapurna Homely Meals",
      itemName: "Paneer Butter Masala (150 g)",
      rate30: 53,
      rate60: 48,
      rate100: 44,
      packagingIncluded: true,
      maxCapacity: 90,
      cutoff: "2:30 PM",
      status: "Pending Review",
      submittedAt: "2026-12-22"
    }
  ],

  // Demand waitlist captured when students enter an unmapped pincode
  campusRequests: [
    {
      id: "REQ-101",
      pincode: "721302",
      collegeName: "IIT Kharagpur",
      contact: "9831100221",
      requestedAt: "2026-12-22"
    }
  ]
};
