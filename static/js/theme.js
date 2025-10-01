document.addEventListener("DOMContentLoaded", () => {
    console.log("theme.js is running!");

    const html = document.documentElement;
    const toggle = document.getElementById("dark-mode-toggle");

    // Function to apply dark or light mode
    const applyTheme = (theme) => {
        if (theme === "dark") {
            html.classList.add("dark"); // Tailwind
            html.setAttribute("data-theme", "dark"); // Vanilla CSS if needed
            if (toggle) toggle.checked = true;
        } else {
            html.classList.remove("dark");
            html.setAttribute("data-theme", "light");
            if (toggle) toggle.checked = false;
        }
    };

    // Apply saved theme on page load
    const savedTheme = localStorage.getItem("theme") || "light";
    applyTheme(savedTheme);

    if (toggle) {
        toggle.addEventListener("change", () => {
            const newTheme = toggle.checked ? "dark" : "light";
            localStorage.setItem("theme", newTheme);
            applyTheme(newTheme);
        });
    }
});
