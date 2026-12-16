document.addEventListener("DOMContentLoaded", function () {
  const filterBy = document.getElementById("filterBy");
  const searchBox = document.getElementById("searchBox");
  const tenantTableBody = document.querySelector("#tenantTable tbody");

  // Update placeholder when filter changes
  filterBy.addEventListener("change", () => {
    const selected = filterBy.options[filterBy.selectedIndex].text;
    searchBox.placeholder = `Search ${selected}...`;
  });

  // Live search with AJAX (JSON response)
  searchBox.addEventListener("input", () => {
    const query = searchBox.value.trim();
    const filter = filterBy.value;

    fetch(`/tenants/?query=${encodeURIComponent(query)}&filter_by=${filter}`, {
      headers: { "X-Requested-With": "XMLHttpRequest" }
    })
      .then(response => response.json())
      .then(data => {
        tenantTableBody.innerHTML = "";
        data.tenants.forEach(t => {
          tenantTableBody.innerHTML += `
            <tr>
              <td>${t.full_name}</td>
              <td>${t.email}</td>
              <td>${t.phone_number}</td>
              <td>${t.aadhaar_number}</td>
              <td>${t.joining_date}</td>
              <td>${t.monthly_rent}</td>
              <td>${t.security_deposit}</td>
              <td>${t.room_number__room_number}</td>
              <td>${t.status}</td>
              <td>
                <a href="/tenant/update/${t.id}/" class="btn btn-sm btn-warning">
                  <i class="fa fa-edit"></i>
                </a>
                <a href="/tenant/delete/${t.id}/" class="btn btn-sm btn-danger">
                  <i class="fa fa-trash"></i>
                </a>
              </td>
            </tr>`;
        });

        // If no results, show a message
        if (data.tenants.length === 0) {
          tenantTableBody.innerHTML = `
            <tr>
              <td colspan="10" class="text-center">No tenants found</td>
            </tr>`;
        }
      })
      .catch(error => {
        console.error("Error fetching tenants:", error);
      });
  });
});
