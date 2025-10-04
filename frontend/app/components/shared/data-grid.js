import { LitElement, html, css } from '../../vendor/lit/index.js';

class TdmsDataGrid extends LitElement {
  static properties = {
    columns: { type: Array },
    rows: { type: Array },
    emptyLabel: { type: String }
  };

  static styles = css`
    :host {
      display: block;
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    thead {
      background: #eff6ff;
    }
    th,
    td {
      text-align: left;
      padding: 0.65rem 0.9rem;
      border-bottom: 1px solid #e2e8f0;
      font-size: 0.9rem;
    }
    tbody tr:hover {
      background: #f8fafc;
    }
    .empty {
      padding: 1rem;
      text-align: center;
      color: var(--tdms-text-muted);
    }
  `;

  constructor() {
    super();
    this.columns = [];
    this.rows = [];
    this.emptyLabel = 'No records yet';
  }

  render() {
    if (!this.rows?.length) {
      return html`<div class="empty">${this.emptyLabel}</div>`;
    }

    return html`
      <div class="data-grid">
        <table>
          <thead>
            <tr>
              ${this.columns.map((col) => html`<th>${col.label}</th>`)}
            </tr>
          </thead>
          <tbody>
            ${this.rows.map((row) =>
              html`<tr>
                ${this.columns.map((col) => html`<td>${col.render ? col.render(row) : row[col.key] ?? ''}</td>`)}
              </tr>`
            )}
          </tbody>
        </table>
      </div>
    `;
  }
}

customElements.define('tdms-data-grid', TdmsDataGrid);




