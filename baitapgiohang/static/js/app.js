document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("form[onsubmit]").forEach(form => {
    form.addEventListener("submit", event => {
      if (form.getAttribute("onsubmit") && !confirm("Bạn có chắc chắn muốn thực hiện thao tác này?")) event.preventDefault();
    });
  });
});
