import { LitElement, html, css } from '../../vendor/lit/index.js';
import { api, API_BASE_URL } from '../../api.js';
import '../shared/data-grid.js';
import '../shared/form-dialog.js';
import '../shared/spinner.js';
import { store } from '../../store.js';

class TdmsTemplateManager extends LitElement {
  static properties = {
    templates: { type: Array },
    selectedTemplate: { type: Object },
    loading: { type: Boolean },
    uploadInFlight: { type: Boolean }
  };

  static styles = css`
    :host {
      display: block;
    }
    .wrapper {
      display: grid;
      grid-template-columns: 320px 1fr;
      gap: 1.5rem;
    }
    sl-card::part(base) {
      border-radius: var(--tdms-radius);
    }
    input[type='file'] {
      margin-top: 0.75rem;
    }
  `;

  constructor() {
    super();
    this.templates = [];
    this.loading = true;
    this.uploadInFlight = false;
  }

  connectedCallback() {
    super.connectedCallback();
    this.refresh();
  }

  async refresh() {
    this.loading = true;
    try {
      this.templates = await api.get('/templates');
      if (this.templates.length) {
        await this.loadTemplateDetail(this.templates[0].id);
      }
    } catch (error) {
      store.pushNotification(`Template load failed: ${error.message}`, 'error');
    } finally {
      this.loading = false;
    }
  }

  async loadTemplateDetail(templateId) {
    try {
      this.selectedTemplate = await api.get(`/templates/${templateId}`);
    } catch (error) {
      store.pushNotification(`Template detail failed: ${error.message}`, 'error');
    }
  }

  selectTemplate(template) {
    this.loadTemplateDetail(template.id);
  }

  openCreateDialog() {
    this.renderRoot.querySelector('#templateDialog').show();
  }

  async handleCreate(event) {
    try {
      await api.post('/templates', event.detail);
      store.pushNotification('Template created', 'success');
      this.refresh();
    } catch (error) {
      store.pushNotification(`Create template failed: ${error.message}`, 'error');
    }
  }

  exportXlsx(template) {
    const url = `${API_BASE_URL}/templates/${template.id}/export.xlsx`;
    window.open(url, '_blank');
  }

  async ingestFile(event) {
    const file = event.target.files?.[0];
    if (!file || !this.selectedTemplate) return;
    this.uploadInFlight = true;
    try {
      await api.upload(`/templates/${this.selectedTemplate.id}/ingest`, file);
      store.pushNotification('Ingestion started', 'success');
    } catch (error) {
      store.pushNotification(`Ingestion failed: ${error.message}`, 'error');
    } finally {
      this.uploadInFlight = false;
      event.target.value = '';
    }
  }

  renderTemplatesList() {
    return html`
      <sl-card>
        <div slot="header" class="toolbar">
          <h3>Templates</h3>
          <sl-button size="small" variant="primary" @click=${() => this.openCreateDialog()}>New Template</sl-button>
        </div>
        ${this.loading
          ? html`<tdms-spinner></tdms-spinner>`
          : html`
              <sl-menu>
                ${this.templates.map(
                  (template) => html`
                    <sl-menu-item
                      ?checked=${this.selectedTemplate?.id === template.id}
                      @click=${() => this.selectTemplate(template)}
                    >${template.name}</sl-menu-item>
                  `
                )}
              </sl-menu>
            `}
      </sl-card>
    `;
  }

  renderDetail() {
    const template = this.selectedTemplate;
    if (!template) {
      return html`<sl-card>Select a template to inspect sheets and mappings.</sl-card>`;
    }
    return html`
      <sl-card>
        <div slot="header" class="toolbar">
          <div>
            <h3>${template.name}</h3>
            <p class="muted">${template.description || 'No description provided'}</p>
          </div>
          <sl-button size="small" variant="default" @click=${() => this.exportXlsx(template)}>Export XLSX</sl-button>
        </div>
        <div class="split two">
          ${(template.sheets || []).map(
            (sheet) => html`
              <sl-card>
                <strong>${sheet.name}</strong>
                <p>${sheet.instructions || 'No instructions.'}</p>
                <tdms-data-grid
                  .columns=${[
                    { key: 'measurement_definition_id', label: 'Measurement' },
                    { key: 'column_mappings', label: 'Columns', render: (row) => Object.keys(row.column_mappings || {}).join(', ') || '—' }
                  ]}
                  .rows=${sheet.measurement_mappings || []}
                  emptyLabel="No mappings"
                ></tdms-data-grid>
              </sl-card>
            `
          )}
        </div>
        <div style="margin-top:1.5rem;">
          <label>Ingest Data</label>
          <input type="file" accept=".csv,.xlsx" @change=${(event) => this.ingestFile(event)} />
          ${this.uploadInFlight ? html`<tdms-spinner style="margin-left:0.75rem;"></tdms-spinner>` : null}
        </div>
      </sl-card>
    `;
  }

  renderDialogs() {
    return html`
      <tdms-form-dialog
        id="templateDialog"
        label="Create Template"
        submitLabel="Create"
        @tdms-submit=${(event) => this.handleCreate(event)}
      >
        <sl-input name="name" label="Name" required></sl-input>
        <sl-textarea name="description" label="Description"></sl-textarea>
      </tdms-form-dialog>
    `;
  }

  render() {
    return html`
      ${this.renderDialogs()}
      <div class="wrapper">
        ${this.renderTemplatesList()} ${this.renderDetail()}
      </div>
    `;
  }
}

customElements.define('tdms-template-manager', TdmsTemplateManager);




