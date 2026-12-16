let typingTimer;
const debounceDela = 300;

function fetchRooms() {
  const q = document.getElementById("roomSearch").value;
  const status = document.getElementById("statusFilter").value;
  const beds = document.getElementById("bedsFilter").value;

  fetch(`/rooms/?q=${q}&status=${status}&beds=${beds}`, {
    headers: { "X-Requested-With": "XMLHttpRequest" }
  })
    .then(response => response.json())
    .then(data => {
      const tbody = document.getElementById("roomsBody");
      tbody.innerHTML = "";

      if (data.rooms.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">No rooms found.</td></tr>`;
      } else {
        data.rooms.forEach(room => {
          tbody.innerHTML += `
            <tr>
              <td>${room.room_number}</td>
              <td>${room.number_of_beds}</td>
              <td>${room.occupied_beds}</td>
              <td>${room.remaining_beds}</td>
              <td>
                <span class="badge ${room.status === "Full" ? "bg-danger" : "bg-success"}">${room.status}</span>
              </td>
              <td>
                <a href="/rooms/update/${room.id}/" class="btn btn-sm btn-warning"><i class="fa fa-edit"></i></a>
                <a href="/rooms/delete/${room.id}/" class="btn btn-sm btn-danger"><i class="fa fa-trash"></i></a>
              </td>
            </tr>`;
        });
      }
    });
}

// ✅ Live search on typing
document.getElementById("roomSearch").addEventListener("input", fetchRooms);

// ✅ Filters update instantly
document.getElementById("statusFilter").addEventListener("change", fetchRooms);
document.getElementById("bedsFilter").addEventListener("change", fetchRooms);

// Initial load
fetchRooms();
