// Highlight selected seat
document.addEventListener("DOMContentLoaded", () => {
    const seats = document.querySelectorAll(".seat input[type='checkbox']");

    seats.forEach(seat => {
        seat.addEventListener("change", () => {
            if (seat.checked) {
                seat.parentElement.classList.add("selected");
            } else {
                seat.parentElement.classList.remove("selected");
            }
        });
    });
});

// Smooth scroll for buttons or sections (optional)
function smoothScroll(target) {
    document.querySelector(target).scrollIntoView({
        behavior: "smooth"
    });
}

// Simple show/hide password (optional)
function togglePassword(id) {
    let field = document.getElementById(id);
    field.type = field.type === "password" ? "text" : "password";
}
