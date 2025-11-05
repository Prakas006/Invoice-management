// Simple billing app: presets, localStorage, and WhatsApp link
(() => {
  const SETTINGS_KEY = 'billing_app_settings_v1';
  const BILLS_KEY = 'billing_app_bills_v1';

  const defaults = {
    productName: 'Sample Product',
    productPrice: 9.99,
    shopAddress: '123 Main St, YourCity',
    whatsappNumber: '' // fill with international number without + (e.g. 15551234567)
  };

  // elements
  const $ = sel => document.querySelector(sel);
  const productNameEl = $('#productName');
  const productPriceEl = $('#productPrice');
  const shopAddressEl = $('#shopAddress');
  const whatsappNumberEl = $('#whatsappNumber');
  const saveSettingsBtn = $('#saveSettings');
  const resetSettingsBtn = $('#resetSettings');
  const quantityEl = $('#quantity');
  const generateBtn = $('#generate');
  const billArea = $('#billArea');
  const viewSavedBtn = $('#viewSaved');
  const savedSection = $('#savedSection');
  const savedList = $('#savedList');
  const closeSavedBtn = $('#closeSaved');
  const clearSavedBtn = $('#clearSaved');

  function loadSettings(){
    try{
      const raw = localStorage.getItem(SETTINGS_KEY);
      return raw ? JSON.parse(raw) : {...defaults};
    }catch(e){
      return {...defaults};
    }
  }

  function saveSettings(s){
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(s));
    applySettingsToForm(s);
  }

  function resetDefaults(){
    localStorage.removeItem(SETTINGS_KEY);
    const s = {...defaults};
    saveSettings(s);
  }

  function applySettingsToForm(s){
    productNameEl.value = s.productName;
    productPriceEl.value = s.productPrice;
    shopAddressEl.value = s.shopAddress;
    whatsappNumberEl.value = s.whatsappNumber;
  }

  function readFormSettings(){
    return {
      productName: productNameEl.value || defaults.productName,
      productPrice: parseFloat(productPriceEl.value) || defaults.productPrice,
      shopAddress: shopAddressEl.value || defaults.shopAddress,
      whatsappNumber: whatsappNumberEl.value.trim()
    };
  }

  function saveBill(bill){
    const arr = getBills();
    arr.push(bill);
    localStorage.setItem(BILLS_KEY, JSON.stringify(arr));
  }

  function getBills(){
    try{
      const raw = localStorage.getItem(BILLS_KEY);
      return raw ? JSON.parse(raw) : [];
    }catch(e){
      return [];
    }
  }

  function formatCurrency(n){
    return new Intl.NumberFormat(undefined,{style:'currency',currency:'USD'}).format(n);
  }

  function renderBill(bill){
    const html = [];
    html.push(`<strong>Bill ID:</strong> ${bill.id}`);
    html.push(`<div><strong>Product:</strong> ${escapeHtml(bill.productName)}</div>`);
    html.push(`<div><strong>Unit price:</strong> ${formatCurrency(bill.unitPrice)}</div>`);
    html.push(`<div><strong>Quantity:</strong> ${bill.quantity}</div>`);
    html.push(`<div><strong>Total:</strong> ${formatCurrency(bill.total)}</div>`);
    html.push(`<div><strong>Shop:</strong> ${escapeHtml(bill.shopAddress)}</div>`);
    html.push(`<div><strong>Date:</strong> ${new Date(bill.date).toLocaleString()}</div>`);
    html.push(`<div class="row" style="margin-top:8px"><button id="sendBtn">Send via WhatsApp</button><button id="saveTxt">Download TXT</button></div>`);
    billArea.innerHTML = html.join('');

    $('#sendBtn').addEventListener('click', () => {
      openWhatsApp(bill.whatsappNumber, billToMessage(bill));
    });
    $('#saveTxt').addEventListener('click', () => {
      downloadText(`bill-${bill.id}.txt`, billToMessage(bill));
    });
  }

  function billToMessage(b){
    return `Bill ID: ${b.id}\nProduct: ${b.productName}\nUnit price: ${b.unitPrice}\nQuantity: ${b.quantity}\nTotal: ${b.total}\nShop: ${b.shopAddress}\nDate: ${new Date(b.date).toLocaleString()}`;
  }

  function downloadText(filename, text){
    const blob = new Blob([text],{type:'text/plain'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = filename; document.body.appendChild(a); a.click(); a.remove();
    URL.revokeObjectURL(url);
  }

  function openWhatsApp(phone, message){
    const cleaned = sanitizePhone(phone);
    if(!cleaned){
      alert('Please set a valid WhatsApp number in settings (international format, no + or leading zeros).');
      return;
    }
    const encoded = encodeURIComponent(message);
    const url = `https://wa.me/${cleaned}?text=${encoded}`;
    window.open(url, '_blank');
  }

  function sanitizePhone(s){
    if(!s) return '';
    // remove spaces, plus, dashes, parentheses
    const cleaned = s.replace(/[\s()+-]/g,'');
    // basic digits check
    return /^\d{6,15}$/.test(cleaned) ? cleaned : '';
  }

  function escapeHtml(str){
    return String(str)
      .replace(/&/g,'&amp;')
      .replace(/</g,'&lt;')
      .replace(/>/g,'&gt;')
      .replace(/"/g,'&quot;')
      .replace(/'/g,'&#039;');
  }

  function showSaved(){
    const bills = getBills().slice().reverse();
    savedList.innerHTML = '';
    if(bills.length === 0){
      savedList.innerHTML = '<li>No saved bills</li>';
    }else{
      bills.forEach(b => {
        const li = document.createElement('li');
        li.innerHTML = `${escapeHtml(b.productName)} — ${formatCurrency(b.total)} <br/><small>${new Date(b.date).toLocaleString()}</small> <div class="row" style="margin-top:6px"><button data-id="${b.id}" class="open">Open</button><button data-id="${b.id}" class="send">WhatsApp</button></div>`;
        savedList.appendChild(li);
      });
      savedList.querySelectorAll('button.open').forEach(btn => {
        btn.addEventListener('click', e => {
          const id = e.currentTarget.dataset.id;
          const b = getBills().find(x=>x.id==id);
          if(b) renderBill(b);
        });
      });
      savedList.querySelectorAll('button.send').forEach(btn => {
        btn.addEventListener('click', e => {
          const id = e.currentTarget.dataset.id;
          const b = getBills().find(x=>x.id==id);
          if(b) openWhatsApp(b.whatsappNumber, billToMessage(b));
        });
      });
    }
    savedSection.hidden = false;
  }

  function clearAllSaved(){
    if(!confirm('Clear all saved bills?')) return;
    localStorage.removeItem(BILLS_KEY);
    showSaved();
  }

  // wire up
  saveSettingsBtn.addEventListener('click', () => {
    const s = readFormSettings();
    saveSettings(s);
    alert('Settings saved');
  });
  resetSettingsBtn.addEventListener('click', () => {
    if(confirm('Reset settings to defaults?')) resetDefaults();
  });
  generateBtn.addEventListener('click', () => {
    const s = readFormSettings();
    const qty = Math.max(1, parseInt(quantityEl.value || '1',10));
    const total = +(s.productPrice * qty).toFixed(2);
    const bill = {
      id: Date.now().toString(36),
      productName: s.productName,
      unitPrice: s.productPrice,
      quantity: qty,
      total: total,
      shopAddress: s.shopAddress,
      whatsappNumber: s.whatsappNumber,
      date: new Date().toISOString()
    };
    saveBill(bill);
    renderBill(bill);
  });
  viewSavedBtn.addEventListener('click', showSaved);
  closeSavedBtn.addEventListener('click', ()=> savedSection.hidden = true);
  clearSavedBtn.addEventListener('click', clearAllSaved);

  // init
  const initSettings = loadSettings();
  applySettingsToForm(initSettings);

})();
