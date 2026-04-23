import { LitElement, html } from "lit";
import { customElement, property } from "lit/decorators.js";
import { unsafeCSS } from "lit";
import globalStyles from "../index.css?inline";
import type { FaceMatchResponse } from "../types";

@customElement("result-card")
export class ResultCard extends LitElement {
  static styles = [unsafeCSS(globalStyles)];

  @property({ type: Object })
  match!: FaceMatchResponse;

  @property({ type: Number })
  rank!: number;

  private handleFeedback(isVerified: boolean) {
    this.dispatchEvent(
      new CustomEvent("feedback", {
        detail: { faceEventId: this.match.id, isVerified },
        bubbles: true,
        composed: true,
      })
    );
  }

  render() {
    if (!this.match) return html``;

    const simScore = (this.match.similarity_score * 100).toFixed(1);
    
    // Format timestamp if it's a video (> 0)
    let timeFormatted = null;
    if (this.match.timestamp_sec > 0) {
      const totalSeconds = Math.floor(this.match.timestamp_sec);
      const hours = Math.floor(totalSeconds / 3600);
      const minutes = Math.floor((totalSeconds % 3600) / 60);
      const seconds = totalSeconds % 60;
      timeFormatted = [
        hours.toString().padStart(2, '0'),
        minutes.toString().padStart(2, '0'),
        seconds.toString().padStart(2, '0')
      ].join(':');
    }

    // Handle image path correctly, avoiding protocol-relative double slashes
    const imgSrc = this.match.thumbnail_path 
      ? (this.match.thumbnail_path.startsWith('/') ? `/data${this.match.thumbnail_path}` : `/data/${this.match.thumbnail_path}`)
      : null;

    return html`
      <div class="card bg-base-100 shadow-md border border-base-200 overflow-hidden hover:shadow-lg transition-all duration-300 transform hover:-translate-y-1 group">
        <figure class="px-4 pt-4 relative bg-base-200/50">
          <div class="absolute top-6 left-6 badge badge-primary shadow-sm text-xs font-bold z-10">
            #${this.rank}
          </div>
          ${imgSrc
            ? html`<img
                src="${imgSrc}"
                alt="Match Thumbnail"
                class="rounded-xl object-cover h-48 w-full shadow-sm group-hover:scale-105 transition-transform duration-500"
                onerror="this.src='https://placehold.co/200x200?text=No+Image'"
              />`
            : html`<div class="rounded-xl bg-base-200 h-48 w-full flex items-center justify-center shadow-inner">
                <span class="text-base-content/50 font-medium">No Image</span>
              </div>`}
        </figure>
        <div class="card-body p-4 flex flex-col gap-3">
          <div class="flex justify-between items-start gap-2">
            <h3 class="card-title text-sm font-semibold truncate flex-1" title="${this.match.file_path}">
              ${this.match.file_path.split("/").pop() || this.match.file_path.split("\\").pop() || "Unknown File"}
            </h3>
            <div class="badge badge-success badge-sm gap-1 font-mono font-bold whitespace-nowrap">
              ${simScore}%
            </div>
          </div>
          
          <div class="text-xs text-base-content/70 grid grid-cols-2 gap-2 bg-base-200/50 p-2 rounded-lg">
            <div class="flex flex-col">
              <span class="font-semibold text-base-content/50 text-[10px] uppercase">Type</span>
              <span class="capitalize">${this.match.file_type}</span>
            </div>
            <div class="flex flex-col">
              <span class="font-semibold text-base-content/50 text-[10px] uppercase">Time</span>
              ${timeFormatted
                ? html`<span class="font-mono">${timeFormatted}</span>`
                : html`<span class="italic opacity-50">N/A</span>`}
            </div>
          </div>

          <div class="flex justify-between items-center mt-2 pt-3 border-t border-base-200">
            <span class="text-[11px] font-medium text-base-content/60 uppercase tracking-wider">Is this you?</span>
            <div class="join">
              <button
                class="btn btn-xs btn-outline btn-error join-item px-3"
                @click=${() => this.handleFeedback(false)}
                title="Not Me"
              >
                No
              </button>
              <button
                class="btn btn-xs btn-outline btn-success join-item px-3"
                @click=${() => this.handleFeedback(true)}
                title="Yes, it's me"
              >
                Yes
              </button>
            </div>
          </div>
        </div>
      </div>
    `;
  }
}
