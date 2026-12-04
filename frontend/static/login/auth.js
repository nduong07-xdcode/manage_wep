(async function () {
  const el = id => document.getElementById(id);
  const form = el('login-form');
  const email = el('email');
  const password = el('password');
  const submit = form.querySelector('.submit');
  const params = new URLSearchParams(location.search);
  const authorizationId = params.get('authorization_id');
  const destination = params.get('next') === 'iris' ? '/apps/iris' : '/';
  let mode = 'login';
  let auth;
  let busy = false;
  const titles = {login:'Đăng nhập', signup:'Tạo tài khoản', forgot:'Gửi liên kết khôi phục',
    reset:'Lưu mật khẩu mới', consent:'Tiếp tục', logout:'Đăng xuất'};
  function setMode(next) {
    mode = next;
    setNightMode(false);
    password.value = '';
    const needsEmail = ['login','signup','forgot'].includes(mode);
    const needsPassword = ['login','signup','reset'].includes(mode);
    email.disabled = !needsEmail;
    password.disabled = !needsPassword;
    email.closest('.field').hidden = !needsEmail;
    password.closest('.field').hidden = !needsPassword;
    password.autocomplete = mode === 'login' ? 'current-password' : 'new-password';
    el('login-title').textContent = titles[mode];
    submit.firstChild.textContent = titles[mode] + ' ';
    el('forgot-password').hidden = mode !== 'login';
    el('signup').closest('p').hidden = mode === 'reset' || mode === 'logout';
    el('switch-label').textContent = mode === 'login' ? 'Chưa có tài khoản?' : '';
    el('signup').textContent = mode === 'login' ? 'Đăng ký' : mode === 'consent' ? 'Từ chối' : 'Quay lại đăng nhập';
    statusMessage.textContent = '';
  }
  async function requestSession(token) {
    const headers = {'X-Portal-Session':'1'};
    if (token) headers.Authorization = 'Bearer ' + token;
    const response = await fetch('/auth/session', {method:'POST', headers});
    if (!response.ok) throw new Error('Không thể xác nhận phiên đăng nhập. Vui lòng thử lại.');
  }
  function value(result) {
    if (result.error) throw result.error;
    return result.data;
  }
  async function continueSession(session) {
    await requestSession(session.access_token);
    if (!authorizationId) return location.replace(destination);
    const details = value(await auth.oauth.getAuthorizationDetails(authorizationId));
    if (details.redirect_url) return location.replace(details.redirect_url);
    setMode('consent');
    statusMessage.textContent = 'Tiếp tục đến ' + details.client.name + ' bằng tài khoản ' + session.user.email + '?';
  }
  async function run(action) {
    if (busy) return;
    busy = true;
    submit.disabled = true;
    try { await action(); }
    catch (err) { statusMessage.textContent = err.message || 'Không kết nối được dịch vụ đăng nhập.'; }
    finally { busy = false; submit.disabled = false; }
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    run(async () => {
      if (!auth) throw new Error('Dịch vụ đăng nhập chưa sẵn sàng.');
      const credentials = {email:email.value.trim(), password:password.value};
      if (mode === 'logout') {
        value(await auth.signOut({scope:'local'}));
        await requestSession(null);
        return location.replace('/login');
      }
      if (mode === 'consent') {
        const data = value(await auth.oauth.approveAuthorization(authorizationId, {skipBrowserRedirect:true}));
        return location.replace(data.redirect_url);
      }
      if (mode === 'forgot') {
        value(await auth.resetPasswordForEmail(credentials.email, {redirectTo:location.origin+'/login?mode=reset'}));
        statusMessage.textContent = 'Kiểm tra email để mở liên kết khôi phục.';
      } else if (mode === 'reset') {
        value(await auth.updateUser({password:credentials.password}));
        await continueSession(value(await auth.getSession()).session);
      } else if (mode === 'signup') {
        const data = value(await auth.signUp({...credentials, options:{emailRedirectTo:location.href.split('#')[0]}}));
        if (data.session) return continueSession(data.session);
        setMode('login');
        statusMessage.textContent = 'Kiểm tra email để xác nhận tài khoản rồi đăng nhập.';
      } else {
        await continueSession(value(await auth.signInWithPassword(credentials)).session);
      }
    });
  });
  el('signup').onclick = () => {
    if (busy) return;
    if (mode === 'consent') return run(async () => {
      const data = value(await auth.oauth.denyAuthorization(authorizationId, {skipBrowserRedirect:true}));
      location.replace(data.redirect_url);
    });
    setMode(mode === 'login' ? 'signup' : 'login');
  };
  el('forgot-password').onclick = () => { if (!busy) setMode('forgot'); };
  await run(async () => {
    const cfg = document.body.dataset;
    auth = supabase.createClient(cfg.url,cfg.key).auth;
    const session = value(await auth.getSession()).session;
    if (params.get('mode') === 'logout') return setMode('logout');
    if (params.get('mode') === 'reset' && session) return setMode('reset');
    if (session) return continueSession(session);
    setMode('login');
  });
})();
