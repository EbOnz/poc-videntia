import { LitElement, html } from "lit";
import { customElement, state } from "lit/decorators.js";
import { unsafeCSS } from "lit";
import globalStyles from "../index.css?inline";

@customElement("search-form")
export class SearchForm extends LitElement {
  static styles = [unsafeCSS(globalStyles)];

  @state()
  private selectedFile: File | null = null;

  @state()
  private previewUrl: string | null = null;

  private handleFileChange(event: Event) {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.selectedFile = input.files[0];
      if (this.previewUrl) {
        URL.revokeObjectURL(this.previewUrl);
      }
      this.previewUrl = URL.createObjectURL(this.selectedFile);
    }
  }

  private handleSubmit(event: Event) {
    event.preventDefault();
    if (this.selectedFile) {
      this.dispatchEvent(
        new CustomEvent("search", {
          detail: { file: this.selectedFile },
          bubbles: true,
          composed: true,
        })
      );
    }
  }

  render() {
    return html`
      <div class="card bg-base-100 shadow-xl max-w-md mx-auto border border-base-200">
        <div class="card-body">
          <h2 class="card-title text-center block text-2xl font-bold">Videntia Face Search</h2>
          <form @submit=${this.handleSubmit} class="space-y-4 mt-4">
            <div class="form-control w-full">
              <label class="label">
                <span class="label-text">Select a face image to find</span>
              </label>
              <input
                type="file"
                accept="image/*"
                class="file-input file-input-bordered file-input-primary w-full"
                @change=${this.handleFileChange}
                required
              />
            </div>
            
            ${this.previewUrl
              ? html`
                  <div class="mt-4 flex justify-center">
                    <div class="avatar">
                      <div class="w-48 rounded-xl ring ring-primary ring-offset-base-100 ring-offset-2">
                        <img src=${this.previewUrl} alt="Preview" class="object-cover" />
                      </div>
                    </div>
                  </div>
                `
              : ""}

            <div class="card-actions justify-end mt-6">
              <button
                type="submit"
                class="btn btn-primary w-full"
                ?disabled=${!this.selectedFile}
              >
                Search
              </button>
            </div>
          </form>
        </div>
      </div>
    `;
  }
}
