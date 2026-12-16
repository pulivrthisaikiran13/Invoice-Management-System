function fetchPayments() {
  const q = document.getElementById("paymentSearch").value;
  const date = document.getElementById("dateFilter").value;
  const status = document.getElementById("statusFilter").value;

  fetch(`/payments/?q=${q}&date=${date}&status=${status}`, {
    headers: { "X-Requested-With": "XMLHttpRequest" }
  })
    .then(response => response.json())
    .then(data => {
      const tbody = document.getElementById("paymentsBody");
      tbody.innerHTML = "";

      if (data.payments.length === 0) {
        tbody.innerHTML = `<tr><td colspan="7" class="text-center text-muted">No payments found.</td></tr>`;
      } else {
        data.payments.forEach(p => {
          tbody.innerHTML += `
            <tr>
              <td>${p.tenant}</td>
              <td>${p.room_number}</td>
              <td>${p.rent}</td>
              <td>${p.total_amount}</td>
              <td>${p.payment_date}</td>
              <td>${p.payment_method}</td>
              <td><span class="badge ${p.status === "Paid" ? "bg-success" : "bg-danger"}">${p.status}</span></td>
              <td>
                <a href="/payments/update/${p.id}/" class="btn btn-sm btn-warning"><i class="fa fa-edit"></i></a>
                <a href="/payments/delete/${p.id}/" class="btn btn-sm btn-danger"><i class="fa fa-trash"></i></a>
              </td>
            </tr>`;
        });
      }
    });
}

// ✅ Attach events
document.getElementById("paymentSearch").addEventListener("input", fetchPayments);
document.getElementById("dateFilter").addEventListener("change", fetchPayments);
document.getElementById("statusFilter").addEventListener("change", fetchPayments);

// Initial load
fetchPayments();
