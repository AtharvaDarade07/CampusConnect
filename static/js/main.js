// CampusConnect client-side UI helpers
document.addEventListener("DOMContentLoaded", () => {
  const toggleBtn = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  // Filter study group dropdown by selected course on Share Resource page
  const courseSelect = document.getElementById("shareCourseSelect");
  const groupSelect = document.getElementById("shareGroupSelect");
  if (courseSelect && groupSelect) {
    const allOptions = Array.from(groupSelect.options);
    const filterGroups = () => {
      const cid = courseSelect.value;
      groupSelect.innerHTML = "";
      allOptions.forEach((opt) => {
        if (!opt.value || opt.dataset.courseId === cid) {
          groupSelect.appendChild(opt.cloneNode(true));
        }
      });
    };
    courseSelect.addEventListener("change", filterGroups);
    filterGroups();
  }
});
