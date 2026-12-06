
const bookingDialog = document.getElementById('offer-demo');
const times = Array.from(bookingDialog.querySelectorAll('[data-time]'));
function selectTime(selected) {
  times.forEach(button => button.setAttribute('aria-pressed', String(button === selected)));
}
document.addEventListener('click', event => {
  const button = event.target.closest('button[data-act],button[data-time]');
  if (!button) return;
  if (button.hasAttribute('data-time')) {
    selectTime(button);
    return;
  }
  switch (button.dataset.act) {
    case 'follow':
      button.setAttribute('aria-pressed', String(button.getAttribute('aria-pressed') !== 'true'));
      break;
    case 'trip':
      selectTime(times[0]);
      bookingDialog.querySelector('.trip-form').hidden = false;
      bookingDialog.querySelector('.booking-result').hidden = true;
      bookingDialog.showModal();
      bookingDialog.scrollTop = 0;
      break;
    case 'book':
      bookingDialog.querySelector('.chosen-time').textContent = times.find(option => option.getAttribute('aria-pressed') === 'true').textContent;
      bookingDialog.querySelector('.trip-form').hidden = true;
      bookingDialog.querySelector('.booking-result').hidden = false;
      bookingDialog.querySelector('[data-act="close"]').focus({preventScroll:true});
      break;
    case 'close':
      bookingDialog.close();
      break;
  }
});
document.addEventListener('keydown', event => {
  if (bookingDialog.open || event.target.closest('button[data-act]')) {
    if ([' ', 'Enter', 'Escape', 'ArrowLeft', 'ArrowRight'].includes(event.key)) event.stopImmediatePropagation();
  }
}, true);

/* Navigate within the rendered kit using the existing presentation controls. */
document.addEventListener('click', event => {
  const link = event.target.closest('a[data-stage-link]');
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  const section = document.getElementById(link.hash.slice(1));
  if (!section) return;
  event.preventDefault();
  const wrappers = [...document.querySelectorAll('.wrap')];
  const wrapper = section.closest('.wrap');
  if (!wrapper) return;
  if (document.documentElement.classList.contains('pres')) {
    const delta = wrappers.indexOf(wrapper) - wrappers.findIndex(item => item.classList.contains('cur'));
    const control = document.getElementById(delta > 0 ? 'pnext' : 'pprev');
    for (let count = 0; count < Math.abs(delta); count++) control.click();
  } else {
    window.scrollTo({top:wrapper.offsetTop-64,behavior:'instant'});
  }
  const heading = section.querySelector('h2');
  heading.tabIndex = -1;
  heading.focus({preventScroll:true});
});
document.addEventListener('keydown', event => {
  if (event.key === 'Enter' && event.target.closest('a[data-stage-link]')) {
    event.preventDefault();
    event.stopImmediatePropagation();
    event.target.closest('a').click();
  }
}, true);
