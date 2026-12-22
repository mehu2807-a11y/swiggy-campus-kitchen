/* ==========================================================================
   Swiggy Campus Kitchen (Mess++) — Seed Data & Configuration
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
    campusName: "Residential Campus · Phase 1",
    activeKitchenName: "SpiceCraft Kitchen",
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

  messMenu: [
    { name: "Steamed Basmati Rice", keep: true },
    { name: "3 Phulka Rotis", keep: true },
    { name: "Yellow Dal Tadka", keep: true },
    { name: "Lauki Sabzi", keep: false }
  ],

  pickupPoints: [
    { id: "block-a", name: "Hostel Block A Gate", window: "8:00 PM – 8:30 PM", staff: "Desk #1 · Rahul" },
    { id: "block-b", name: "Hostel Block B Lobby", window: "8:05 PM – 8:35 PM", staff: "Desk #2 · Sneha" },
    { id: "girls-hostel", name: "Girls Hostel Reception", window: "8:00 PM – 8:40 PM", staff: "Desk #3 · Ananya" },
    { id: "academic-quad", name: "Central Library Canopy", window: "8:10 PM – 8:45 PM", staff: "Desk #4 · Vikram" }
  ],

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
      hostel: "Hostel Block A",
      room: "A-204"
    },
    {
      role: "restaurant",
      name: "SpiceCraft Kitchen",
      email: "kitchen@spicecraft.in",
      phone: "9876543210",
      pass: "kitchen123",
      kitchenId: "spicecraft"
    }
  ],

  orders: [
    {
      id: "CK-4821",
      customerName: "Aarav Sharma",
      customerPhone: "9810012345",
      pickupId: "block-a",
      pickupName: "Hostel Block A Gate",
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
      customerName: "Meera Joshi",
      customerPhone: "9820011223",
      pickupId: "girls-hostel",
      pickupName: "Girls Hostel Reception",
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
      customerName: "Rohan Verma",
      customerPhone: "9830044556",
      pickupId: "block-b",
      pickupName: "Hostel Block B Lobby",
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
      customerName: "Kabir Singh",
      customerPhone: "9840077889",
      pickupId: "block-a",
      pickupName: "Hostel Block A Gate",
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
      customerName: "Divya Menon",
      customerPhone: "9850099001",
      pickupId: "academic-quad",
      pickupName: "Central Library Canopy",
      room: "G-215",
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
      kitchenName: "SpiceCraft Kitchen",
      itemName: "Slow-Cooked Dal Makhani (150 g)",
      rate30: 33,
      rate60: 30,
      rate100: 27,
      packagingIncluded: true,
      maxCapacity: 140,
      cutoff: "3:00 PM",
      status: "Approved",
      submittedAt: "2026-12-21"
    },
    {
      id: "QT-103",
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
  ]
};
