(function(){
  const LIST_KEY = 'pc_docs';
  const USER_KEY = 'pc_user_id';
  const fileList = document.getElementById('fileList');
  if(!fileList) return;

  let docs = [];

  function render(){
    fileList.innerHTML = '';
    if (!docs.length){
      const empty = document.createElement('div');
      empty.className = 'fileItem';
      empty.innerHTML = '<span style="color:#6b7280">No documents uploaded yet.</span><span class="docId"></span>';
      fileList.appendChild(empty);
      return;
    }
    docs.forEach(d=>{
      const item = document.createElement('div');
      item.className='fileItem';
      const shortId = d.doc_id ? d.doc_id.substring(0, 12) + '...' : '';
      item.innerHTML = `<span title="${d.filename}">${d.filename}</span><span class="docId" title="${d.doc_id}">${shortId}</span>`;
      fileList.appendChild(item);
    });
  }

  function add(doc_id, filename){
    // Check if already exists
    const exists = docs.find(d => d.doc_id === doc_id);
    if (!exists) {
      docs.unshift({ doc_id, filename }); // Add to beginning
    }
    localStorage.setItem(LIST_KEY, JSON.stringify(docs));
    render();
  }

  async function loadFromServer(){
    try {
      const userId = localStorage.getItem(USER_KEY) || 'user123';
      const response = await fetch('/api/documents', {
        headers: { 'X-User-Id': userId }
      });
      
      if (response.ok) {
        const data = await response.json();
        if (data.documents && data.documents.length > 0) {
          // Merge with localStorage, preferring server data
          docs = data.documents.map(d => ({
            doc_id: d.doc_id,
            filename: d.filename
          }));
          localStorage.setItem(LIST_KEY, JSON.stringify(docs));
          render();
          console.log(`Loaded ${docs.length} documents from server`);
        } else {
          // Try localStorage fallback
          try { 
            docs = JSON.parse(localStorage.getItem(LIST_KEY) || '[]'); 
          } catch { 
            docs = []; 
          }
          render();
        }
      } else {
        console.warn('Failed to load documents from server, using localStorage');
        try { 
          docs = JSON.parse(localStorage.getItem(LIST_KEY) || '[]'); 
        } catch { 
          docs = []; 
        }
        render();
      }
    } catch (error) {
      console.error('Error loading documents:', error);
      // Fallback to localStorage
      try { 
        docs = JSON.parse(localStorage.getItem(LIST_KEY) || '[]'); 
      } catch { 
        docs = []; 
      }
      render();
    }
  }

  // Load documents from server on page load
  loadFromServer();

  // expose a tiny API
  window.DocViewer = { add, render, loadFromServer };
})();
