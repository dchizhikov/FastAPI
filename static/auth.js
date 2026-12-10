async function doLogin(e) {
  e.preventDefault();
  const msg = document.getElementById("msg");
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  try {
    const resp = await fetch("/login", {
      method: "POST",
      // /login принимает form-data (OAuth2PasswordRequestForm), не JSON
      body: new URLSearchParams({ username, password }),
    });

    if (!resp.ok) {
      msg.textContent = "Ошибка сервера: " + resp.status;
      console.error("Server error:", await resp.text());
      return;
    }

    const data = await resp.json();

    // проверка: пришел ли вообще токен
    if (!data.access_token) {
      msg.textContent = "Сервер не вернул токен!";
      console.error("No token in response:", data);
      return;
    }

    localStorage.setItem("token", data.access_token);

    // кука: браузер сам будет прикладывать её к каждому запросу.
    // Secure — обязательно для HTTPS (fly.dev), иначе браузер игнорирует
    document.cookie = "access_token=" + data.access_token +
      "; path=/; max-age=86400; SameSite=Lax; Secure";

    console.log("Cookie set successfully:", document.cookie);
    window.location.href = "/cabinet";
  } catch (error) {
    msg.textContent = "Произошла ошибка: " + error.message;
    console.error("Login error:", error);
  }
}
