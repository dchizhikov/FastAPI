// имя из JWT, если он есть — payload лежит во второй части токена
(function () {
  const token = localStorage.getItem("token") ||
    document.cookie.split("; ").find(c => c.startsWith("access_token="))?.split("=")[1];
  if (!token) return;
  try {
    const payload = JSON.parse(atob(token.split(".")[1]));
    if (payload.sub) document.getElementById("username").textContent = payload.sub;
  } catch (e) { /* не JWT — оставляем "друг" */ }
})();

function logout() {
  localStorage.removeItem("token");
  document.cookie = "access_token=; path=/; max-age=0; SameSite=Lax; Secure";
  window.location.href = "/";
}
