export interface FaceMatchResponse {
  id: number;
  file_id: number;
  file_path: string;
  file_type: string;
  thumbnail_path?: string;
  timestamp_sec: number;
  confidence_score?: number;
  similarity_score: number;
  is_verified?: boolean;
}

export interface SearchResponse {
  query_image_path: string;
  matches: FaceMatchResponse[];
}

export interface FeedbackRequest {
  face_event_id: number;
  is_verified: boolean;
}
