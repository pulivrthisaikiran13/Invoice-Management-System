function fetchInvoices() {
  const q = document.getElementById("invoiceSearch").value;
  const filter = document.getElementById("invoiceFilter").value;
  const date = document.getElementById("invoiceDateFilter").value;

  fetch(`/invoices/?q=${q}&filter=${filter}&date=${date}`, {
    headers: { "X-Requested-With": "XMLHttpRequest" }
  })
    .then(response => response.json())
    .then(data => {
      const tbody = document.getElementById("invoicesBody");
      tbody.innerHTML = "";

      if (data.invoices.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">No invoices found.</td></tr>`;
      } else {
        data.invoices.forEach(inv => {
          tbody.innerHTML += `
            <tr>
              <td>${inv.invoice_number}</td>
              <td>${inv.tenant}</td>
              <td>${inv.room_number}</td>
              <td>${inv.amount_paid}</td>
              <td>${inv.pg_name}</td>
              <td>${inv.payment_date}</td>
              <td>
                <a href="${inv.update_url}" class="btn btn-sm btn-warning"><i class="fa fa-edit"></i></a>
                <a href="${inv.delete_url}" class="btn btn-sm btn-danger"><i class="fa fa-trash"></i></a>
                <a href="${inv.pdf_url}" target="_blank" class="btn btn-sm btn-primary" title="Download PDF"><i class="fa fa-download"></i></a>
                <button type="button" class="btn btn-sm btn-danger" onclick="sendInvoiceAction('${inv.id}', 'email')"><i class="fa fa-envelope"></i></button>
                <button type="button" class="btn btn-sm btn-success" onclick="sendInvoiceAction('${inv.id}', 'whatsapp')"><i class="fa-brands fa-whatsapp"></i></button>
              </td>
            </tr>`;
        });
      }
    });
}

document.getElementById("invoiceSearch").addEventListener("input", fetchInvoices);
document.getElementById("invoiceDateFilter").addEventListener("change", fetchInvoices);
document.getElementById("invoiceFilter").addEventListener("change", fetchInvoices);
fetchInvoices();
