function fetchMonthlyPayments() {
  const year = document.getElementById("yearSelect").value;
  const month = document.getElementById("monthSelect").value;

  fetch(`/monthly-payments/?year=${year}&month=${month}`, {
    headers: { "X-Requested-With": "XMLHttpRequest" }
  })
    .then(response => response.json())
    .then(data => {
      const tbody = document.getElementById("paymentsBody");
      tbody.innerHTML = "";

      if (data.payments.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">No payments found.</td></tr>`;
      } else {
        data.payments.forEach(p => {
          const statusIcon = p.status === "Paid"
            ? '<i class="fa fa-check text-success"></i>'
            : '<i class="fa fa-times text-danger"></i>';

          tbody.innerHTML += `
            <tr>
              <td>${p.tenant_name}</td>
              <td>${p.room_no}</td>
              <td>${p.mobile_no}</td>
              <td>${p.amount}</td>
              <td>${p.invoice_number || "-"}</td>
              <td>${statusIcon}</td>
            </tr>`;
        });
      }
    });
}

document.getElementById("yearSelect").addEventListener("change", fetchMonthlyPayments);
document.getElementById("monthSelect").addEventListener("change", fetchMonthlyPayments);
document.getElementById("downloadPdf").addEventListener("click", () => {
  const year = document.getElementById("yearSelect").value;
  const month = document.getElementById("monthSelect").value;
  window.location.href = `/monthly-payments/?year=${year}&month=${month}&export=pdf`;
});
