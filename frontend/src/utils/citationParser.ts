export interface ParsedSegment {
  type: 'text' | 'citation';
  content: string;
  paragraphId?: string;
}

export const parseCitationText = (text: string, allowedIds?: string[]): ParsedSegment[] => {
  if (!text) return [];

  // Regex to match any bracketed paragraph ID, not just para_ prefix
  // Captures the whole bracketed part and the ID inside
  const citationRegex = /(\[([a-zA-Z0-9_-]+)\])/g;

  const segments: ParsedSegment[] = [];
  let lastIndex = 0;
  let match;

  while ((match = citationRegex.exec(text)) !== null) {
    const paragraphId = match[2];

    // If allowedIds is provided, filter to only those IDs
    // Otherwise, accept any bracketed ID to avoid false negatives
    const isValidCitation = !allowedIds || allowedIds.includes(paragraphId);

    // Add text before the match
    if (match.index > lastIndex) {
      segments.push({
        type: 'text',
        content: text.slice(lastIndex, match.index),
      });
    }

    if (isValidCitation) {
      // Add as a citation
      segments.push({
        type: 'citation',
        content: match[0], // The full [id] string
        paragraphId: paragraphId, // The captured id
      });
    } else {
      // Add as plain text if not a valid citation
      segments.push({
        type: 'text',
        content: match[0],
      });
    }

    lastIndex = citationRegex.lastIndex;
  }

  // Add remaining text
  if (lastIndex < text.length) {
    segments.push({
      type: 'text',
      content: text.slice(lastIndex),
    });
  }

  return segments;
};
