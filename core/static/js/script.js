console.log("Script loaded successfully!");

// Confirm before deleting
function confirmDelete() {
    return confirm("Are you sure you want to delete this record?");
}

function sendInvoiceAction(invoiceId, actionType) {
  const url = `/api/invoices/${invoiceId}/${actionType}_invoice/`;

  fetch(url, {
    method: 'POST',
    headers: {
      'X-CSRFToken': getCSRFToken(),
      'Content-Type': 'application/json'
    }
  })
  .then(response => response.json())
  .then(data => {
    showToast(data.status || 'Action completed successfully!');
  })
  .catch(error => {
    console.error('Error:', error);
    showToast('Something went wrong while sending the invoice.');
  });
}

function getCSRFToken() {
  const name = 'csrftoken';
  const cookies = document.cookie.split(';');
  for (let cookie of cookies) {
    const trimmed = cookie.trim();
    if (trimmed.startsWith(name + '=')) {
      return trimmed.substring(name.length + 1);
    }
  }
  return '';
}

// Highlight table rows on hover
console.log("Script loaded successfully!");

document.addEventListener("DOMContentLoaded", function() {
  // Highlight table rows on hover
  const rows = document.querySelectorAll("table tr");
  rows.forEach(row => {
    row.addEventListener("mouseover", () => row.style.backgroundColor = "#f1f1f1");
    row.addEventListener("mouseout", () => row.style.backgroundColor = "");
  });

  // Rent autofill logic
  const tenantSelect = document.getElementById("tenantSelect");
  if (tenantSelect) {
    tenantSelect.addEventListener("change", function() {
      const tenantId = this.value;
      console.log("Selected tenant ID:", tenantId);
      if (!tenantId) return;

      fetch(`/api/tenants/${tenantId}/rent_info/`)
        .then(response => {
          if (!response.ok) {
            throw new Error("Network response was not ok");
          }
          return response.json();
        })
        .then(data => {
          console.log("Rent info response:", data);
          if (data && data.monthly_rent !== undefined) {
            document.getElementById("rent").value = data.monthly_rent;
            calculateTotal();
          } else {
            console.warn("monthly_rent not found in response");
          }
        })
        .catch(error => console.error("Error fetching rent:", error));
    });
  }


  // Total calculation logic
  function calculateTotal() {
    const rentField = document.getElementById("rent");
    const extraField = document.getElementById("extraCharges");
    const discountField = document.getElementById("discount");
    const previousField = document.getElementById("previousDue");
    const totalField = document.getElementById("totalAmount");

    if (!rentField || !extraField || !discountField || !previousField || !totalField) return;

    const rent = parseFloat(rentField.value) || 0;
    const extra = parseFloat(extraField.value) || 0;
    const discount = parseFloat(discountField.value) || 0;
    const previousDue = parseFloat(previousField.value) || 0;

    const total = rent + extra + previousDue - discount;
    totalField.value = total.toFixed(2);
  }

  // Attach listeners only if fields exist
  ["rent", "extraCharges", "discount", "previousDue"].forEach(id => {
    const field = document.getElementById(id);
    if (field) field.addEventListener("input", calculateTotal);
  });

  const totalField = document.getElementById("totalAmount");
  if (totalField) totalField.addEventListener("focus", calculateTotal);
});
