import { LitElement, html, css } from "lit";
import { customElement, state } from "lit/decorators.js";
import { unsafeCSS } from "lit";
import globalStyles from "./index.css?inline";

import "./components/search-form";
import "./components/result-card";
import { searchFace, submitFeedback } from "./services/api";
import type { SearchResponse } from "./types";

@customElement("videntia-app")
export class VidentiaApp extends LitElement {
  static styles = [unsafeCSS(globalStyles), css`
    .animate-fade-in-up {
      animation: fadeInUp 0.5s ease-out forwards;
    }
    @keyframes fadeInUp {
      from {
        opacity: 0;
        transform: translateY(20px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }
  `];

  @state()
  private isLoading = false;

  @state()
  private error: string | null = null;

  @state()
  private searchResult: SearchResponse | null = null;

  private async handleSearch(event: CustomEvent<{ file: File }>) {
    this.isLoading = true;
    this.error = null;
    this.searchResult = null;

    try {
      this.searchResult = await searchFace(event.detail.file);
    } catch (err: any) {
      this.error = err.message || "An unknown error occurred during search.";
    } finally {
      this.isLoading = false;
    }
  }

  private async handleFeedback(
    event: CustomEvent<{ faceEventId: number; isVerified: boolean }>
  ) {
    const { faceEventId, isVerified } = event.detail;
    try {
      await submitFeedback(faceEventId, isVerified);
      
      // Update UI optimistically
      if (this.searchResult) {
         this.searchResult = {
           ...this.searchResult,
           matches: this.searchResult.matches.map(m => 
             m.id === faceEventId ? { ...m, is_verified: isVerified } : m
           )
         };
         
         // In a real app we might show a toast notification here
         console.log(`Feedback submitted for faceEventId ${faceEventId}: ${isVerified}`);
      }
    } catch (err: any) {
      console.error("Feedback failed:", err);
      alert(`Feedback failed: ${err.message}`);
    }
  }

  render() {
    return html`
      <div class="min-h-screen bg-base-200 font-sans text-base-content selection:bg-primary selection:text-primary-content pb-12">
        <!-- Navbar -->
        <div class="navbar bg-base-100 shadow-sm sticky top-0 z-50">
          <div class="container mx-auto">
            <div class="flex-1">
              <a class="btn btn-ghost text-xl normal-case gap-2 hover:bg-base-200 transition-colors">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6 text-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <span class="font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-primary to-secondary">Videntia</span>
              </a>
            </div>
            <div class="flex-none">
              <div class="badge badge-primary badge-outline text-xs font-bold px-3 py-3 shadow-sm border-2">PoC Phase 4</div>
            </div>
          </div>
        </div>

        <!-- Main Content -->
        <main class="container mx-auto px-4 mt-12 max-w-7xl">
          
          <!-- Header Section -->
          <div class="text-center mb-12 animate-fade-in-up" style="animation-duration: 0.8s">
            <h1 class="text-4xl md:text-5xl font-extrabold tracking-tight mb-4">AI Face Recognition</h1>
            <p class="text-base-content/60 max-w-2xl mx-auto text-lg">
              Upload a face image to search across our database of photos and videos.
              Powered by <span class="font-semibold text-base-content/80">InsightFace</span> and <span class="font-semibold text-base-content/80">DirectML</span>.
            </p>
          </div>

          <!-- Search Form Section -->
          <section class="mb-16 relative z-10 animate-fade-in-up" style="animation-delay: 0.2s">
            <search-form @search=${this.handleSearch}></search-form>
          </section>

          <!-- Loading State -->
          ${this.isLoading
            ? html`
                <div class="flex flex-col items-center justify-center py-16 animate-fade-in-up">
                  <span class="loading loading-infinity loading-lg text-primary mb-6 w-16"></span>
                  <p class="text-lg font-medium text-base-content/70 animate-pulse tracking-wide">Extracting features & searching database...</p>
                </div>
              `
            : ""}

          <!-- Error State -->
          ${this.error
            ? html`
                <div class="alert alert-error max-w-2xl mx-auto shadow-lg mb-8 animate-fade-in-up">
                  <svg xmlns="http://www.w3.org/2000/svg" class="stroke-current shrink-0 h-6 w-6" fill="none" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                  <span><strong>Error:</strong> ${this.error}</span>
                </div>
              `
            : ""}

          <!-- Results Section -->
          ${this.searchResult && !this.isLoading
            ? html`
                <section class="animate-fade-in-up" style="animation-delay: 0.1s">
                  <div class="divider mb-8">
                    <span class="text-lg font-semibold text-base-content/70 px-4">
                      Found <span class="text-primary font-bold">${this.searchResult.matches.length}</span> Matches
                    </span>
                  </div>
                  
                  ${this.searchResult.matches.length === 0
                    ? html`
                        <div class="text-center py-16 bg-base-100/50 rounded-3xl shadow-sm border border-base-200/50 max-w-2xl mx-auto">
                          <div class="text-6xl mb-6 opacity-80">🔍</div>
                          <h3 class="text-2xl font-bold mb-3">No matches found</h3>
                          <p class="text-base-content/60 text-lg">Try uploading a different image or adjust your database.</p>
                        </div>
                      `
                    : html`
                        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
                          ${this.searchResult.matches.map(
                            (match, index) => html`
                              <result-card
                                .match=${match}
                                .rank=${index + 1}
                                @feedback=${this.handleFeedback}
                              ></result-card>
                            `
                          )}
                        </div>
                      `}
                </section>
              `
            : ""}
        </main>
      </div>
    `;
  }
}
