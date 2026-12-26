// Entry of the demo build: the real interface, with the backend replaced by demo/api.ts.
import { createDemoApi } from './api';
import { API_BASE } from '../src/config';

const handle = createDemoApi();
window.fetch = async (input, init) => {
    const url = new URL(input instanceof Request ? input.url : input, window.location.href);
    return handle(url.pathname.slice(API_BASE.length) + url.search, init);
};

localStorage.setItem('em_token', 'demo'); // opens without the login screen

const badge = document.createElement('div');
badge.textContent = 'Dane demonstracyjne';
badge.style.cssText = 'position:fixed;left:50%;bottom:12px;transform:translateX(-50%);z-index:2000;pointer-events:none;'
    + 'background:#0f172a;color:#fff;font:700 11px/1 system-ui,sans-serif;padding:8px 14px;border-radius:999px;opacity:.85';
document.body.append(badge);

import('../src/main');
