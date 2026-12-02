
// Xac nhan truoc khi xoa du lieu
function confirmDelete(message) {
    return window.confirm(message || "Bạn có chắc muốn xóa dữ liệu này?");
}

// Tu dong an thong bao sau 4 giay
document.addEventListener("DOMContentLoaded", function () {
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.opacity = "0";

            setTimeout(function () {
                alert.remove();
            }, 300);
        }, 4000);
    });
});
