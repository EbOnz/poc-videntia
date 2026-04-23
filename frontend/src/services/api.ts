import type { SearchResponse, FeedbackRequest } from "../types";

export const searchFace = async (file: File): Promise<SearchResponse> => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch("/api/v1/search/", {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "Search failed");
  }

  return response.json();
};

export const submitFeedback = async (
  faceEventId: number,
  isVerified: boolean
): Promise<void> => {
  const request: FeedbackRequest = {
    face_event_id: faceEventId,
    is_verified: isVerified,
  };

  const response = await fetch("/api/v1/feedback/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "Feedback submission failed");
  }
};
