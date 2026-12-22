/* ==========================================================================
   Swiggy Campus Kitchen (Mess++) — Single Synthetic Store Seed Data
   Active Pincode: 382355 (Palaj, Gandhinagar — Synthetic Demo Store)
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
    defaultPincode: "382355",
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

  // Only ONE synthetic store active right now at pincode 382355.
  // Any other 6-digit pincode shows the "Not deliverable yet / Request My Campus" screen.
  stores: [
    {
      id: "palaj-382355",
      collegeName: "Demo Campus Store · Palaj",
      shortName: "Palaj Campus",
      city: "Gandhinagar",
      pincodes: ["382355"],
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
        { id: "palaj-h1", name: "Hostel Gate 1 (Demo Desk)", window: "8:00 PM – 8:30 PM", staff: "Desk #1 · Rahul" },
        { id: "palaj-h2", name: "Hostel Mess Courtyard", window: "8:05 PM – 8:35 PM", staff: "Desk #2 · Sneha" },
        { id: "palaj-lib", name: "Central Walkway Canopy", window: "8:10 PM – 8:45 PM", staff: "Desk #3 · Ananya" }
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
    }
  ],

  // Master catalog of dishes; visibility is controlled per store / pincode.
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
      hostel: "Hostel Gate 1",
      room: "A-204",
      pincode: "382355"
    },
    {
      role: "restaurant",
      name: "SpiceCraft Kitchen",
      email: "kitchen@spicecraft.in",
      phone: "9876543210",
      pass: "kitchen123",
      kitchenId: "spicecraft",
      storeId: "palaj-382355"
    }
  ],

  orders: [
    {
      id: "CK-4821",
      storeId: "palaj-382355",
      pincode: "382355",
      customerName: "Aarav Sharma",
      customerPhone: "9810012345",
      pickupId: "palaj-h1",
      pickupName: "Hostel Gate 1 (Demo Desk)",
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
      storeId: "palaj-382355",
      pincode: "382355",
      customerName: "Meera Joshi",
      customerPhone: "9820011223",
      pickupId: "palaj-h2",
      pickupName: "Hostel Mess Courtyard",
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
      storeId: "palaj-382355",
      pincode: "382355",
      customerName: "Rohan Verma",
      customerPhone: "9830044556",
      pickupId: "palaj-lib",
      pickupName: "Central Walkway Canopy",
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
      storeId: "palaj-382355",
      pincode: "382355",
      customerName: "Kabir Singh",
      customerPhone: "9840077889",
      pickupId: "palaj-h1",
      pickupName: "Hostel Gate 1 (Demo Desk)",
      room: "A-118",
      items: [{ id: "paneer-dal-duo", name: "Mess++ Power Duo", qty: 1, price: 89 }],
      total: 89,
      paymentMethod: "UPI (GPay / PhonePe)",
      paymentStatus: "Simulated Paid",
      status: "Collected",
      createdAt: "2026-12-22T11:10:00.000Z",
      collectedAt: "2026-12-22T14:35:00.000Z"
    }
  ],

  quotes: [
    {
      id: "QT-101",
      storeId: "palaj-382355",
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
      storeId: "palaj-382355",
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
    }
  ],

  // Demand waitlist captured when students enter any pincode other than 382355
  campusRequests: []
};
