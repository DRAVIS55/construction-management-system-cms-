
document.addEventListener('DOMContentLoaded', function(){
  // fetch notifications to keep panel dynamic (if API available)
  fetch('/api/notifications/').then(r=>r.json()).then(data=>{
    const list = document.getElementById('notif-list');
    if(!list) return;
    list.innerHTML = '';
    data.notifications.forEach(n => {
      const d = document.createElement('div');
      d.className = 'notif';
      d.innerHTML = `<div class="avatar">${n.image ? '<img src="'+n.image+'"/>' : 'N'}</div><div class="meta"><strong>${n.title}</strong><p>${n.message.substring(0,60)}</p></div>`;
      list.appendChild(d);
    });
  }).catch(()=>{});
});
