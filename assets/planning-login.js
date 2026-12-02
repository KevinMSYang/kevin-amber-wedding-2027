// This is a browser-only deterrent. The static JSON remains publicly accessible.
const planningLogin = {
  username: 'planning',
  digest: '01f903d2e82cf78705e294c30f1c365e53a690dea78fa1b2e409301ec28e9eb5',
};
let planningUnlocked = false;

async function unlockPlanning() {
  const sessionKey = 'wedding-planning-unlocked';
  const storage = (() => {
    try { return window.sessionStorage; } catch { return null; }
  })();
  try { planningUnlocked ||= storage?.getItem(sessionKey) === planningLogin.digest; } catch {}
  if (!planningUnlocked) {
    const main = document.getElementById('main');
    main.innerHTML = `<section class="planning-login card">
      <h1>Planning Dashboard</h1>
      <p>請登入後查看婚禮規劃。</p>
      <form id="planning-signin">
        <label for="planning-username">帳號</label>
        <input id="planning-username" name="username" autocomplete="username" required>
        <label for="planning-password">密碼</label>
        <input id="planning-password" name="password" type="password" autocomplete="current-password" required>
        <button type="submit">登入</button>
        <p id="planning-login-status" role="status"></p>
      </form>
    </section>`;
    await new Promise(resolve => {
      const form = document.getElementById('planning-signin');
      const status = document.getElementById('planning-login-status');
      form.addEventListener('submit', async event => {
        event.preventDefault();
        const { username, password } = form.elements;
        const button = form.querySelector('button');
        button.disabled = true;
        try {
          const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(password.value));
          const digest = Array.from(new Uint8Array(bytes), byte => byte.toString(16).padStart(2, '0')).join('');
          if (username.value.trim() !== planningLogin.username || digest !== planningLogin.digest) {
            status.textContent = '帳號或密碼有誤。';
            password.select();
            return;
          }
          planningUnlocked = true;
          try { storage?.setItem(sessionKey, planningLogin.digest); } catch {}
          resolve();
        } catch {
          status.textContent = '無法登入，請透過 HTTPS 或本機預覽開啟網站。';
        } finally {
          button.disabled = false;
        }
      });
    });
  }
  const logout = document.createElement('button');
  logout.type = 'button';
  logout.textContent = '登出';
  logout.addEventListener('click', () => {
    try { storage?.removeItem(sessionKey); } catch {}
    location.reload();
  });
  document.querySelector('header nav').append(logout);
  return true;
}
