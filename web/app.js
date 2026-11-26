const toastEl = document.getElementById("toast");
const STORAGE_KEY = "parkiq_demo_state_inr_v1";

function showToast(message, isError = false) {
  toastEl.textContent = message;
  toastEl.className = `toast ${isError ? "error" : "success"}`;
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => {
    toastEl.className = "toast hidden";
  }, 5000);
}

// --- Client-side fallback store for static hosting (e.g., GitHub Pages) ---
function createSeedDemoState() {
  const now = Date.now();
  const isoAgo = (mins) => new Date(now - mins * 60000).toISOString();
  const isoAhead = (mins) => new Date(now + mins * 60000).toISOString();
  return {
    tariffs: [
      { vehicle_type: "MOTORCYCLE", hourly_rate: 20.0, grace_minutes: 15, daily_cap: 160.0 },
      { vehicle_type: "CAR", hourly_rate: 40.0, grace_minutes: 15, daily_cap: 320.0 },
      { vehicle_type: "SUV", hourly_rate: 55.0, grace_minutes: 15, daily_cap: 440.0 },
      { vehicle_type: "EV", hourly_rate: 60.0, grace_minutes: 15, daily_cap: 480.0 },
    ],
    slots: [
      { slot_id: "A-101", zone: "Zone A", floor: 1, supported_type: "CAR", status: "OCCUPIED", has_ev_charger: 0 },
      { slot_id: "A-102", zone: "Zone A", floor: 1, supported_type: "CAR", status: "AVAILABLE", has_ev_charger: 0 },
      { slot_id: "A-103", zone: "Zone A", floor: 1, supported_type: "CAR", status: "OCCUPIED", has_ev_charger: 0 },
      { slot_id: "A-104", zone: "Zone A", floor: 1, supported_type: "CAR", status: "RESERVED", has_ev_charger: 0 },
      { slot_id: "A-105", zone: "Zone A", floor: 1, supported_type: "CAR", status: "AVAILABLE", has_ev_charger: 0 },
      { slot_id: "A-106", zone: "Zone A", floor: 1, supported_type: "CAR", status: "AVAILABLE", has_ev_charger: 0 },
      { slot_id: "B-101", zone: "Zone B", floor: 1, supported_type: "EV", status: "OCCUPIED", has_ev_charger: 1 },
      { slot_id: "B-102", zone: "Zone B", floor: 1, supported_type: "EV", status: "AVAILABLE", has_ev_charger: 1 },
      { slot_id: "B-103", zone: "Zone B", floor: 1, supported_type: "EV", status: "RESERVED", has_ev_charger: 1 },
      { slot_id: "B-104", zone: "Zone B", floor: 1, supported_type: "SUV", status: "OCCUPIED", has_ev_charger: 0 },
      { slot_id: "B-105", zone: "Zone B", floor: 1, supported_type: "SUV", status: "AVAILABLE", has_ev_charger: 0 },
      { slot_id: "B-106", zone: "Zone B", floor: 1, supported_type: "SUV", status: "MAINTENANCE", has_ev_charger: 0 },
      { slot_id: "C-201", zone: "Zone C", floor: 2, supported_type: "MOTORCYCLE", status: "OCCUPIED", has_ev_charger: 0 },
      { slot_id: "C-202", zone: "Zone C", floor: 2, supported_type: "MOTORCYCLE", status: "AVAILABLE", has_ev_charger: 0 },
      { slot_id: "C-203", zone: "Zone C", floor: 2, supported_type: "MOTORCYCLE", status: "AVAILABLE", has_ev_charger: 0 },
      { slot_id: "C-204", zone: "Zone C", floor: 2, supported_type: "MOTORCYCLE", status: "AVAILABLE", has_ev_charger: 0 },
      { slot_id: "C-205", zone: "Zone C", floor: 2, supported_type: "CAR", status: "AVAILABLE", has_ev_charger: 0 },
      { slot_id: "C-206", zone: "Zone C", floor: 2, supported_type: "CAR", status: "AVAILABLE", has_ev_charger: 0 },
    ],
    tickets: [
      { ticket_id: "TKT-1005", plate_number: "HR-26-MC-1024", vehicle_type: "MOTORCYCLE", slot_id: "C-201", entry_time: isoAgo(35), exit_time: null, amount_due: 0, status: "ACTIVE" },
      { ticket_id: "TKT-1002", plate_number: "KA-05-MN-7789", vehicle_type: "CAR", slot_id: "A-103", entry_time: isoAgo(52), exit_time: null, amount_due: 0, status: "ACTIVE" },
      { ticket_id: "TKT-1004", plate_number: "UP-16-XY-5540", vehicle_type: "SUV", slot_id: "B-104", entry_time: isoAgo(100), exit_time: null, amount_due: 0, status: "ACTIVE" },
      { ticket_id: "TKT-1001", plate_number: "DL-01-AB-4321", vehicle_type: "CAR", slot_id: "A-101", entry_time: isoAgo(138), exit_time: null, amount_due: 0, status: "ACTIVE" },
      { ticket_id: "TKT-1003", plate_number: "MH-12-EV-9001", vehicle_type: "EV", slot_id: "B-101", entry_time: isoAgo(185), exit_time: null, amount_due: 0, status: "ACTIVE" },
      { ticket_id: "TKT-0999", plate_number: "TN-07-EV-3302", vehicle_type: "EV", slot_id: "B-102", entry_time: isoAgo(300), exit_time: isoAgo(165), amount_due: 180.0, status: "PAID" },
      { ticket_id: "TKT-0998", plate_number: "GJ-01-KL-2190", vehicle_type: "CAR", slot_id: "A-102", entry_time: isoAgo(360), exit_time: isoAgo(195), amount_due: 120.0, status: "PAID" },
    ],
    reservations: [
      { reservation_id: "RES-502", plate_number: "TN-07-EV-3302", vehicle_type: "EV", slot_id: "B-103", owner_name: "Vikram Iyer", start_time: isoAhead(45), end_time: isoAhead(165), status: "CONFIRMED" },
      { reservation_id: "RES-501", plate_number: "DL-09-RS-8812", vehicle_type: "CAR", slot_id: "A-104", owner_name: "Ananya Rao", start_time: isoAhead(25), end_time: isoAhead(205), status: "CONFIRMED" },
    ],
    payments: [
      { payment_id: "PAY-9002", ticket_id: "TKT-0999", amount: 180.0, method: "CARD", paid_at: isoAgo(165) },
      { payment_id: "PAY-9001", ticket_id: "TKT-0998", amount: 120.0, method: "UPI", paid_at: isoAgo(195) },
    ],
  };
}

function loadDemoStore() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    const seeded = createSeedDemoState();
    localStorage.setItem(STORAGE_KEY, JSON.stringify(seeded));
    return seeded;
  }
  return JSON.parse(raw);
}

function saveDemoStore(store) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(store));
}

function calcDemoFee(store, vehicleType, entryIso, exitDate = new Date()) {
  const tariff = store.tariffs.find((t) => t.vehicle_type === vehicleType);
  const mins = (exitDate.getTime() - new Date(entryIso).getTime()) / 60000;
  if (mins <= tariff.grace_minutes) return 0.0;
  const hrs = Math.ceil(mins / 60);
  return Math.round(Math.min(hrs * tariff.hourly_rate, tariff.daily_cap) * 100) / 100;
}

function buildDemoDashboard(store) {
  const counts = { AVAILABLE: 0, OCCUPIED: 0, RESERVED: 0, MAINTENANCE: 0 };
  for (const s of store.slots) counts[s.status] = (counts[s.status] || 0) + 1;
  const now = new Date();
  const tickets = store.tickets.map((t) => ({
    ...t,
    estimated_fee: t.status === "ACTIVE" ? calcDemoFee(store, t.vehicle_type, t.entry_time, now) : t.amount_due,
  }));
  const totalSlots = store.slots.length;
  const totalRevenue = store.payments.reduce((acc, p) => acc + Number(p.amount), 0);
  return {
    metrics: {
      total_slots: totalSlots,
      available: counts.AVAILABLE,
      occupied: counts.OCCUPIED,
      reserved: counts.RESERVED,
      maintenance: counts.MAINTENANCE,
      occupancy_pct: totalSlots ? Math.round(((counts.OCCUPIED + counts.RESERVED) / totalSlots) * 1000) / 10 : 0,
      total_revenue: Math.round(totalRevenue * 100) / 100,
      active_tickets: tickets.filter((t) => t.status === "ACTIVE").length,
    },
    slots: store.slots,
    tickets,
    reservations: store.reservations,
    payments: store.payments,
    tariffs: store.tariffs,
  };
}

function demoApi(path, body = {}) {
  const store = loadDemoStore();
  if (path === "api/dashboard") return buildDemoDashboard(store);

  if (path === "api/checkin") {
    const plate = (body.plate_number || "").trim().toUpperCase();
    const owner = (body.owner_name || "").trim();
    if (!plate || !owner) throw new Error("Plate number and owner name are required.");
    const active = store.tickets.find((t) => t.plate_number === plate && t.status === "ACTIVE");
    if (active) throw new Error(`Vehicle ${plate} already has active ticket ${active.ticket_id}.`);

    let slotId = null;
    const res = store.reservations.find((r) => r.plate_number === plate && r.status === "CONFIRMED");
    if (res) {
      res.status = "CHECKED_IN";
      slotId = res.slot_id;
    } else {
      const slot = store.slots.find((s) => s.supported_type === body.vehicle_type && s.status === "AVAILABLE");
      if (!slot) throw new Error(`No available parking slots for ${body.vehicle_type}.`);
      slotId = slot.slot_id;
    }
    const target = store.slots.find((s) => s.slot_id === slotId);
    target.status = "OCCUPIED";
    const ticket = {
      ticket_id: `TKT-${Math.random().toString(16).slice(2, 8).toUpperCase()}`,
      plate_number: plate,
      vehicle_type: body.vehicle_type,
      slot_id: slotId,
      entry_time: new Date().toISOString(),
      exit_time: null,
      amount_due: 0,
      status: "ACTIVE",
    };
    store.tickets.unshift(ticket);
    saveDemoStore(store);
    return { ticket };
  }

  if (path === "api/checkout") {
    const t = store.tickets.find((x) => x.ticket_id === body.ticket_id);
    if (!t || t.status !== "ACTIVE") throw new Error(`Ticket ${body.ticket_id} is not active.`);
    const now = new Date();
    const fee = calcDemoFee(store, t.vehicle_type, t.entry_time, now);
    t.exit_time = now.toISOString();
    t.amount_due = fee;
    t.status = "PAID";
    const slot = store.slots.find((s) => s.slot_id === t.slot_id);
    if (slot) slot.status = "AVAILABLE";
    const paymentId = `PAY-${Math.random().toString(16).slice(2, 8).toUpperCase()}`;
    store.payments.unshift({
      payment_id: paymentId,
      ticket_id: t.ticket_id,
      amount: fee,
      method: (body.payment_method || "UPI").toUpperCase(),
      paid_at: now.toISOString(),
    });
    saveDemoStore(store);
    return {
      receipt: {
        ticket_id: t.ticket_id,
        plate_number: t.plate_number,
        slot_id: t.slot_id,
        amount_paid: fee,
        payment_id: paymentId,
      },
    };
  }

  if (path === "api/reservations") {
    const plate = (body.plate_number || "").trim().toUpperCase();
    const owner = (body.owner_name || "").trim();
    if (!plate || !owner) throw new Error("Plate number and owner name are required.");
    if (store.reservations.find((r) => r.plate_number === plate && r.status === "CONFIRMED")) {
      throw new Error(`Vehicle ${plate} already has an active reservation.`);
    }
    const slot = store.slots.find((s) => s.supported_type === body.vehicle_type && s.status === "AVAILABLE");
    if (!slot) throw new Error(`No available slot to reserve for ${body.vehicle_type}.`);
    slot.status = "RESERVED";
    const res = {
      reservation_id: `RES-${Math.random().toString(16).slice(2, 7).toUpperCase()}`,
      plate_number: plate,
      vehicle_type: body.vehicle_type,
      slot_id: slot.slot_id,
      owner_name: owner,
      start_time: new Date(Date.now() + 1800000).toISOString(),
      end_time: new Date(Date.now() + (Number(body.duration_hours || 3) * 3600000)).toISOString(),
      status: "CONFIRMED",
    };
    store.reservations.unshift(res);
    saveDemoStore(store);
    return { reservation: res };
  }

  if (path === "api/reservations/cancel") {
    const r = store.reservations.find((x) => x.reservation_id === body.reservation_id);
    if (!r || r.status !== "CONFIRMED") throw new Error("Reservation cannot be cancelled.");
    r.status = "CANCELLED";
    const slot = store.slots.find((s) => s.slot_id === r.slot_id);
    if (slot) slot.status = "AVAILABLE";
    saveDemoStore(store);
    return { status: "cancelled" };
  }

  if (path === "api/slots/maintenance") {
    const slot = store.slots.find((s) => s.slot_id === body.slot_id);
    if (!slot) throw new Error("Slot not found.");
    if (slot.status === "OCCUPIED" || slot.status === "RESERVED") {
      throw new Error(`Slot ${slot.slot_id} is ${slot.status} and cannot enter maintenance.`);
    }
    slot.status = body.maintenance ? "MAINTENANCE" : "AVAILABLE";
    saveDemoStore(store);
    return { status: "updated" };
  }

  throw new Error("Unsupported static demo endpoint.");
}

let useStaticDemo = window.location.hostname.endsWith("github.io");

async function api(path, options = {}) {
  const cleanPath = path.replace(/^\/+/, "");
  if (useStaticDemo) {
    const body = options.body ? JSON.parse(options.body) : {};
    return demoApi(cleanPath, body);
  }
  try {
    const res = await fetch(cleanPath, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const contentType = res.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) {
      useStaticDemo = true;
      return demoApi(cleanPath, options.body ? JSON.parse(options.body) : {});
    }
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Request failed");
    return data;
  } catch (err) {
    if (err instanceof TypeError) {
      useStaticDemo = true;
      return demoApi(cleanPath, options.body ? JSON.parse(options.body) : {});
    }
    throw err;
  }
}

function formatTime(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function renderDashboard(data) {
  const m = data.metrics;
  document.getElementById("kpiTotal").textContent = m.total_slots;
  document.getElementById("kpiAvailable").textContent = m.available;
  document.getElementById("kpiOccupied").textContent = `${m.occupied + m.reserved}`;
  document.getElementById("kpiOccupancyPct").textContent = `${m.occupancy_pct}% utilization`;
  document.getElementById("kpiRevenue").textContent = `₹${m.total_revenue.toFixed(2)}`;
  document.getElementById("kpiActiveTickets").textContent = `${m.active_tickets} active tickets`;

  const grouped = {};
  for (const s of data.slots) {
    const key = `${s.zone} (Floor ${s.floor})`;
    grouped[key] = grouped[key] || [];
    grouped[key].push(s);
  }

  const zonesEl = document.getElementById("slotZones");
  zonesEl.innerHTML = "";
  for (const [label, slots] of Object.entries(grouped)) {
    const block = document.createElement("div");
    block.className = "zone-block";
    block.innerHTML = `<h3>${label}</h3>`;
    const grid = document.createElement("div");
    grid.className = "slots-grid";
    for (const s of slots) {
      const card = document.createElement("div");
      card.className = `slot-card ${s.status}`;
      card.innerHTML = `
        <div class="slot-id">${s.slot_id}</div>
        <div class="slot-type">${s.supported_type}${s.has_ev_charger ? " ⚡" : ""}</div>
        <div class="slot-status">${s.status}</div>
      `;
      if (s.status === "AVAILABLE" || s.status === "MAINTENANCE") {
        card.onclick = () => toggleMaintenance(s.slot_id, s.status === "AVAILABLE");
      }
      grid.appendChild(card);
    }
    block.appendChild(grid);
    zonesEl.appendChild(block);
  }

  document.getElementById("tariffBody").innerHTML = data.tariffs
    .map(
      (t) => `<tr>
        <td><strong>${t.vehicle_type}</strong></td>
        <td>₹${Number(t.hourly_rate).toFixed(2)}/hr</td>
        <td>₹${Number(t.daily_cap).toFixed(2)}</td>
      </tr>`
    )
    .join("");

  document.getElementById("ticketsBody").innerHTML = data.tickets
    .map(
      (t) => `<tr>
        <td><strong>${t.ticket_id}</strong></td>
        <td>${t.plate_number}</td>
        <td>${t.vehicle_type}</td>
        <td><strong>${t.slot_id}</strong></td>
        <td>${formatTime(t.entry_time)}</td>
        <td>₹${Number(t.estimated_fee).toFixed(2)}</td>
        <td><span class="badge ${t.status}">${t.status}</span></td>
        <td>${
          t.status === "ACTIVE"
            ? `<button class="btn mini" onclick="handleCheckout('${t.ticket_id}')">Check Out</button>`
            : "Settled"
        }</td>
      </tr>`
    )
    .join("");

  document.getElementById("reservationsBody").innerHTML = data.reservations
    .map(
      (r) => `<tr>
        <td><strong>${r.reservation_id}</strong></td>
        <td>${r.plate_number}</td>
        <td>${r.owner_name}</td>
        <td>${r.slot_id}</td>
        <td><span class="badge ${r.status}">${r.status}</span></td>
        <td>${
          r.status === "CONFIRMED"
            ? `<button class="btn mini danger" onclick="cancelReservation('${r.reservation_id}')">Cancel</button>`
            : "—"
        }</td>
      </tr>`
    )
    .join("");

  document.getElementById("paymentsBody").innerHTML = data.payments
    .slice(0, 6)
    .map(
      (p) => `<tr>
        <td>${p.payment_id}</td>
        <td>${p.ticket_id}</td>
        <td>${p.method}</td>
        <td><strong>₹${Number(p.amount).toFixed(2)}</strong></td>
      </tr>`
    )
    .join("");
}

async function refresh() {
  try {
    const data = await api("/api/dashboard");
    renderDashboard(data);
  } catch (err) {
    showToast(err.message, true);
  }
}

async function handleCheckout(ticketId) {
  try {
    const res = await api("/api/checkout", {
      method: "POST",
      body: JSON.stringify({ ticket_id: ticketId, payment_method: "UPI" }),
    });
    const r = res.receipt;
    showToast(
      `Checked out ${r.plate_number} (${r.slot_id}) — Paid ₹${r.amount_paid.toFixed(2)} [${r.payment_id}]`
    );
    await refresh();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function cancelReservation(resId) {
  try {
    await api("/api/reservations/cancel", {
      method: "POST",
      body: JSON.stringify({ reservation_id: resId }),
    });
    showToast(`Reservation ${resId} cancelled and slot released.`);
    await refresh();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function toggleMaintenance(slotId, enable) {
  try {
    await api("/api/slots/maintenance", {
      method: "POST",
      body: JSON.stringify({ slot_id: slotId, maintenance: enable }),
    });
    showToast(`Slot ${slotId} marked ${enable ? "MAINTENANCE" : "AVAILABLE"}.`);
    await refresh();
  } catch (err) {
    showToast(err.message, true);
  }
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    const isCheckin = btn.dataset.tab === "checkin";
    document.getElementById("checkinForm").classList.toggle("hidden", !isCheckin);
    document.getElementById("reserveForm").classList.toggle("hidden", isCheckin);
  });
});

document.getElementById("checkinForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await api("/api/checkin", {
      method: "POST",
      body: JSON.stringify({
        plate_number: document.getElementById("ciPlate").value,
        vehicle_type: document.getElementById("ciType").value,
        owner_name: document.getElementById("ciOwner").value,
        phone: document.getElementById("ciPhone").value,
      }),
    });
    showToast(`Ticket ${res.ticket.ticket_id} issued — Assigned to slot ${res.ticket.slot_id}`);
    e.target.reset();
    await refresh();
  } catch (err) {
    showToast(err.message, true);
  }
});

document.getElementById("reserveForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await api("/api/reservations", {
      method: "POST",
      body: JSON.stringify({
        plate_number: document.getElementById("resPlate").value,
        vehicle_type: document.getElementById("resType").value,
        owner_name: document.getElementById("resOwner").value,
        duration_hours: Number(document.getElementById("resHours").value),
      }),
    });
    showToast(
      `Reservation ${res.reservation.reservation_id} confirmed for slot ${res.reservation.slot_id}`
    );
    e.target.reset();
    await refresh();
  } catch (err) {
    showToast(err.message, true);
  }
});

setInterval(() => {
  document.getElementById("clockPill").textContent = new Date().toLocaleTimeString();
}, 1000);
document.getElementById("clockPill").textContent = new Date().toLocaleTimeString();

const params = new URLSearchParams(window.location.search);
if (params.get("tab") === "reserve") {
  document.querySelector('[data-tab="reserve"]').click();
}
if (params.get("toast")) {
  showToast(params.get("toast"), false);
}

refresh();
