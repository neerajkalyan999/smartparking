const toastEl = document.getElementById("toast");

function showToast(message, isError = false) {
  toastEl.textContent = message;
  toastEl.className = `toast ${isError ? "error" : "success"}`;
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => {
    toastEl.className = "toast hidden";
  }, 5000);
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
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
  document.getElementById("kpiRevenue").textContent = `$${m.total_revenue.toFixed(2)}`;
  document.getElementById("kpiActiveTickets").textContent = `${m.active_tickets} active tickets`;

  // Group slots by Zone + Floor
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
        <td>$${Number(t.hourly_rate).toFixed(2)}/hr</td>
        <td>$${Number(t.daily_cap).toFixed(2)}</td>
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
        <td>$${Number(t.estimated_fee).toFixed(2)}</td>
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
        <td><strong>$${Number(p.amount).toFixed(2)}</strong></td>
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
      `Checked out ${r.plate_number} (${r.slot_id}) — Paid $${r.amount_paid.toFixed(2)} [${r.payment_id}]`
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
