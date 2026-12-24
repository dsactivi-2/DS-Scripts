// ==UserScript==
// @name         GitHub /oc Autocomplete (alle Repos)
// @namespace    https://github.com/dsactivi-2
// @version      1.6.0
// @description  Dreistufiges /oc-Menü: Sprache → Kategorie → GitHub-Actions-Trigger, der als Frage an OpenCode eingefügt wird.
// @match        https://github.com/*
// @match        https://*.github.com/*
// @run-at       document-idle
// @grant        none
// @noframes
// ==/UserScript==

(() => {
  'use strict';

  if (window.top !== window.self) return;

  const LANGUAGES = [
    { key: '', command: '/oc', label: '/oc', desc: 'Deutsch · weiter mit Kategorie und Trigger' },
    { key: 'b', command: '/ocb', label: '/ocb', desc: 'Bosnisch · weiter mit Kategorie und Trigger' },
    { key: 'e', command: '/oce', label: '/oce', desc: 'Englisch · weiter mit Kategorie und Trigger' },
  ];

  const CATEGORIES = [
    {
      label: 'Code & Repository',
      triggers: [
        'push',
        'create',
        'delete',
        'fork',
        'status',
        'watch',
        'gollum',
        'public',
        'page_build',
        'branch_protection_rule',
      ],
    },
    {
      label: 'Pull Requests & Reviews',
      triggers: [
        'pull_request',
        'pull_request_target',
        'pull_request_comment',
        'pull_request_review',
        'pull_request_review_comment',
        'merge_group',
      ],
    },
    {
      label: 'Issues & Diskussionen',
      triggers: ['issues', 'issue_comment', 'label', 'milestone', 'discussion', 'discussion_comment'],
    },
    {
      label: 'Checks, Releases & Deployments',
      triggers: [
        'check_run',
        'check_suite',
        'deployment',
        'deployment_status',
        'release',
        'registry_package',
        'image_version',
      ],
    },
    {
      label: 'Steuerung & Zeit',
      triggers: ['schedule', 'repository_dispatch', 'workflow_dispatch', 'workflow_call', 'workflow_run'],
    },
  ];

  function questionFor(trigger, language) {
    if (language === '/ocb') {
      return `/ocb ask Objasni mi GitHub Actions trigger „${trigger}“ jednostavnim riječima i kako da ga postavim u workflowu.`;
    }
    if (language === '/oce') {
      return `/oce ask Explain the GitHub Actions trigger "${trigger}" in simple words and how I set it up in a workflow.`;
    }
    return `/oc ask Erkläre mir den GitHub-Actions-Trigger „${trigger}“ in einfachen Worten und wie ich ihn in einem Workflow einrichte.`;
  }

  const TEXTAREA_SELECTOR = [
    'textarea[name="comment[body]"]',
    'textarea[name="issue_comment[body]"]',
    'textarea[name="pull_request_review[body]"]',
    'textarea#new_comment_field',
    'textarea#pull_request_review_body',
    'textarea.js-comment-field',
    'textarea[placeholder*="Markdown" i]',
    'textarea[placeholder*="comment" i]',
    'textarea[aria-label*="Markdown" i]',
    'textarea[aria-label*="comment" i]',
  ].join(',');

  const host = document.createElement('div');
  host.id = 'oc-autocomplete-host';
  const shadow = host.attachShadow({ mode: 'open' });
  shadow.innerHTML = `
    <style>
      .menu {
        position: fixed;
        z-index: 2147483647;
        display: none;
        min-width: 360px;
        max-width: min(540px, calc(100vw - 16px));
        max-height: min(460px, calc(100vh - 24px));
        overflow-y: auto;
        background: #ffffff;
        color: #1f2328;
        border: 1px solid #d1d9e0;
        border-radius: 12px;
        box-shadow: 0 8px 24px rgba(31, 35, 40, 0.18);
        font: 13px/1.35 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      }
      .title {
        padding: 8px 12px 4px;
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        opacity: 0.65;
        position: sticky;
        top: 0;
        background: inherit;
      }
      .item {
        display: flex;
        flex-direction: column;
        gap: 1px;
        padding: 7px 12px;
        cursor: pointer;
        border-left: 3px solid transparent;
      }
      .item.active {
        background: #ddf4ff;
        border-left-color: #0969da;
      }
      .cmd {
        font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
        font-weight: 600;
        font-size: 13px;
      }
      .desc {
        font-size: 12px;
        opacity: 0.78;
      }
      .footer {
        padding: 6px 12px 8px;
        font-size: 11px;
        opacity: 0.62;
        border-top: 1px solid #d1d9e0;
        position: sticky;
        bottom: 0;
        background: inherit;
      }
      @media (prefers-color-scheme: dark) {
        .menu { background: #151b23; color: #f0f6fc; border-color: #3d444d; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5); }
        .item.active { background: #1f3b5c; border-left-color: #4493f8; }
        .footer { border-top-color: #3d444d; }
      }
    </style>
    <div class="menu" role="listbox" aria-label="OpenCode-Befehle">
      <div class="title">Sprache wählen</div>
      <div class="items"></div>
      <div class="footer">↑↓ auswählen · Enter/Tab übernehmen · Esc schließen</div>
    </div>
  `;
  const menu = shadow.querySelector('.menu');
  const titleEl = shadow.querySelector('.title');
  const itemsEl = shadow.querySelector('.items');

  let activeTextarea = null;
  let matches = [];
  let activeIndex = 0;
  let lastStateKey = null;
  let currentState = null;
  let visible = false;

  const isCommentTextarea = (el) => el instanceof HTMLTextAreaElement && el.matches(TEXTAREA_SELECTOR);

  function hideMenu() {
    visible = false;
    menu.style.display = 'none';
  }

  function positionMenu() {
    if (!visible || !activeTextarea || !activeTextarea.isConnected) return;
    const rect = activeTextarea.getBoundingClientRect();
    const menuRect = menu.getBoundingClientRect();
    let left = Math.min(rect.left, window.innerWidth - menuRect.width - 8);
    left = Math.max(8, left);
    let top = rect.bottom + 6;
    if (top + menuRect.height > window.innerHeight - 8) {
      top = Math.max(8, rect.top - menuRect.height - 6);
    }
    menu.style.left = `${left}px`;
    menu.style.top = `${top}px`;
  }

  function renderItems() {
    itemsEl.replaceChildren();
    matches.forEach((option, index) => {
      const item = document.createElement('div');
      item.className = 'item' + (index === activeIndex ? ' active' : '');
      item.setAttribute('role', 'option');
      item.setAttribute('aria-selected', index === activeIndex ? 'true' : 'false');
      const cmd = document.createElement('span');
      cmd.className = 'cmd';
      cmd.textContent = option.label;
      const desc = document.createElement('span');
      desc.className = 'desc';
      desc.textContent = option.desc;
      item.append(cmd, desc);
      item.addEventListener('mousedown', (event) => {
        event.preventDefault();
        choose(index);
      });
      itemsEl.appendChild(item);
    });
    const active = itemsEl.querySelector('.item.active');
    if (active && active.scrollIntoView) active.scrollIntoView({ block: 'nearest' });
  }

  function showMenu() {
    renderItems();
    menu.style.display = 'block';
    visible = true;
    positionMenu();
  }

  function parseValue(value) {
    // Stufe 1: /oc, /ocb oder /oce wird gerade getippt.
    let match = /^\/oc([a-z]*)$/.exec(value);
    if (match) {
      return { stage: 1, command: '', token: match[1].toLowerCase(), category: null };
    }
    // Sprache ist gewählt; danach optional ein Filterwort für Kategorie oder Trigger.
    match = /^\/(ocb|oce|oc)\s+(.*)$/.exec(value);
    if (!match) return null;
    const command = '/' + match[1];
    const rest = match[2];
    // Stufe 3: Kategorie ist gewählt; dahinter optional ein Filterwort für den Trigger.
    for (const category of CATEGORIES) {
      if (rest.toLowerCase().startsWith(category.label.toLowerCase())) {
        const after = rest.slice(category.label.length);
        if (after === '') {
          return { stage: 3, command, category, token: '' };
        }
        if (/^\s+[a-z_]*$/i.test(after)) {
          return { stage: 3, command, category, token: after.trim().toLowerCase() };
        }
        return null;
      }
    }
    // Stufe 2: Kategorie wird gerade getippt.
    if (/^[a-z]*$/i.test(rest)) {
      return { stage: 2, command, category: null, token: rest.toLowerCase() };
    }
    return null;
  }

  function update(textarea) {
    if (!isCommentTextarea(textarea)) {
      if (activeTextarea === textarea) hideMenu();
      return;
    }
    if (textarea.selectionStart !== textarea.value.length) {
      hideMenu();
      return;
    }
    activeTextarea = textarea;
    const parsed = parseValue(textarea.value);
    if (!parsed) {
      hideMenu();
      return;
    }
    let next;
    let title;
    if (parsed.stage === 1) {
      next = LANGUAGES.filter((language) => language.key.startsWith(parsed.token));
      title = 'Stufe 1 · Sprache wählen';
    } else if (parsed.stage === 2) {
      next = CATEGORIES.filter((category) => category.label.toLowerCase().startsWith(parsed.token)).map(
        (category) => ({
          label: category.label,
          desc: `${category.triggers.length} Trigger · weiter zu Stufe 3`,
        }),
      );
      title = `Stufe 2 · Kategorie für ${parsed.command} wählen`;
    } else {
      next = parsed.category.triggers
        .filter((trigger) => trigger.startsWith(parsed.token))
        .map((trigger) => ({ label: trigger, desc: 'als Frage an OpenCode einfügen' }));
      title = `Stufe 3 · Trigger in „${parsed.category.label}“ wählen`;
    }
    if (next.length === 0) {
      hideMenu();
      return;
    }
    const stateKey = `${parsed.stage}|${parsed.command}|${parsed.category ? parsed.category.label : ''}|${parsed.token}`;
    if (stateKey !== lastStateKey) {
      lastStateKey = stateKey;
      activeIndex = 0;
    }
    currentState = parsed;
    titleEl.textContent = title;
    matches = next;
    activeIndex = Math.min(activeIndex, matches.length - 1);
    showMenu();
  }

  function choose(index) {
    const option = matches[index];
    if (!option || !activeTextarea || !currentState) return;
    const textarea = activeTextarea;
    const state = currentState;
    let newValue;
    let finished = false;
    if (state.stage === 1) {
      // Sprache wählt die Unterbefehle dieser Sprache.
      newValue = `${option.command} `;
    } else if (state.stage === 2) {
      // Kategorie wird in das Feld geschrieben; dadurch erscheinen die Trigger darunter.
      newValue = `${state.command} ${option.label} `;
    } else {
      // Trigger gewählt: fertige Frage an den Bot einfügen.
      newValue = questionFor(option.label, state.command);
      finished = true;
    }
    const setter = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set;
    setter.call(textarea, newValue);
    textarea.focus();
    textarea.setSelectionRange(newValue.length, newValue.length);
    textarea.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: newValue }));
    if (finished) hideMenu();
  }

  document.addEventListener('focusin', (event) => {
    if (isCommentTextarea(event.target)) update(event.target);
  });

  document.addEventListener('input', (event) => {
    if (!isCommentTextarea(event.target)) return;
    activeTextarea = event.target;
    lastStateKey = null;
    update(event.target);
  });

  document.addEventListener('keydown', (event) => {
    if (!visible || !activeTextarea || event.target !== activeTextarea || matches.length === 0) return;
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      event.stopPropagation();
      activeIndex = (activeIndex + 1) % matches.length;
      renderItems();
    } else if (event.key === 'ArrowUp') {
      event.preventDefault();
      event.stopPropagation();
      activeIndex = (activeIndex - 1 + matches.length) % matches.length;
      renderItems();
    } else if (event.key === 'Enter' || event.key === 'Tab') {
      if (event.key === 'Tab' && event.shiftKey) return;
      event.preventDefault();
      event.stopPropagation();
      choose(activeIndex);
    } else if (event.key === 'Escape') {
      event.preventDefault();
      event.stopPropagation();
      hideMenu();
    }
  }, true);

  document.addEventListener('pointerdown', (event) => {
    if (!visible) return;
    if (event.target === activeTextarea || event.target === host) return;
    hideMenu();
  }, true);

  window.addEventListener('scroll', positionMenu, true);
  window.addEventListener('resize', positionMenu);
  document.documentElement.appendChild(host);
})();
