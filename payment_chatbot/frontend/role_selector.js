(function(){
  const ROLE_KEY = 'pc_role';
  const sel = document.getElementById('roleSel');
  if(!sel) return;

  const roles = [
    { value:'product_lead', label:'Product Lead' },
    { value:'tech_lead', label:'Tech Lead' },
    { value:'compliance_lead', label:'Compliance Lead' },
    { value:'bank_alliance_lead', label:'Bank Alliance Lead' },
    { value:'general', label:'General' }
  ];

  // Build options only once
  if (!sel.options.length) {
    roles.forEach(r=>{
      const opt = document.createElement('option');
      opt.value = r.value; opt.textContent = r.label;
      sel.appendChild(opt);
    });
  }

  // Restore previous selection or default
  const saved = localStorage.getItem(ROLE_KEY) || 'product_lead';
  sel.value = roles.some(r=>r.value===saved) ? saved : 'product_lead';

  sel.addEventListener('change', ()=>{
    localStorage.setItem(ROLE_KEY, sel.value);
  });
})();
