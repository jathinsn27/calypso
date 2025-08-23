
import { GoogleGenAI, Type } from "@google/genai";
import type { AgentResponse, CalendarData } from '../types';

const API_KEY = process.env.API_KEY;

if (!API_KEY) {
  console.warn("API_KEY environment variable not set. Using a mock response.");
}

const ai = API_KEY ? new GoogleGenAI({ apiKey: API_KEY }) : null;

const MOCK_RESPONSE: AgentResponse = {
  assignedPerson: "John",
  taskTitle: "Pick up Max",
  startTime: new Date(new Date().setDate(new Date().getDate() + 1)).toISOString().replace(/\.\d{3}Z$/, 'Z').replace(/T\d{2}/, 'T15'),
  endTime: new Date(new Date().setDate(new Date().getDate() + 1)).toISOString().replace(/\.\d{3}Z$/, 'Z').replace(/T\d{2}/, 'T16'),
  reasoning: "John has a completely open schedule tomorrow afternoon, making him the ideal person for the pickup.",
};

export const getTaskAssignment = async (
  prompt: string,
  calendars: CalendarData[],
  currentDate: Date
): Promise<AgentResponse> => {
  if (!ai) {
    return new Promise(resolve => setTimeout(() => resolve(MOCK_RESPONSE), 1500));
  }

  const systemInstruction = `You are LifeOps, an expert family logistics coordinator. Your task is to analyze a user's request and a set of family calendars to find the best person to handle a task.
The user's request will contain relative time references like "tomorrow" or "today". Use the provided current date to resolve these to absolute dates.
Today's Date: ${currentDate.toISOString().split('T')[0]}

Analyze the calendars and find an open slot for the requested task. Prioritize finding a person with no conflicting events.

Respond ONLY with a JSON object. Do not include any other text or markdown formatting.`;

  const responseSchema = {
    type: Type.OBJECT,
    properties: {
      assignedPerson: { 
        type: Type.STRING,
        description: "The name of the person assigned to the task. Should be one of the calendar owners.",
        nullable: true
      },
      taskTitle: {
        type: Type.STRING,
        description: "A short, descriptive title for the new calendar event.",
        nullable: true
      },
      startTime: {
        type: Type.STRING,
        description: "The ISO 8601 formatted start time for the event (e.g., 'YYYY-MM-DDTHH:mm:ss').",
        nullable: true
      },
      endTime: {
        type: Type.STRING,
        description: "The ISO 8601 formatted end time for the event (e.g., 'YYYY-MM-DDTHH:mm:ss').",
        nullable: true
      },
      reasoning: {
        type: Type.STRING,
        description: "A brief, user-friendly explanation of why this person was chosen, or why no one could be assigned."
      }
    },
    required: ["assignedPerson", "taskTitle", "startTime", "endTime", "reasoning"]
  };
  
  const fullPrompt = `
    User Request: "${prompt}"

    Family Calendars (JSON):
    ${JSON.stringify(calendars, null, 2)}
  `;

  try {
    const response = await ai.models.generateContent({
        model: "gemini-2.5-flash",
        contents: fullPrompt,
        config: {
            systemInstruction: systemInstruction,
            responseMimeType: "application/json",
            responseSchema: responseSchema,
        }
    });
    
    const jsonText = response.text.trim();
    return JSON.parse(jsonText) as AgentResponse;

  } catch (error) {
    console.error("Error generating content from Gemini:", error);
    throw new Error("Failed to get a valid response from the AI model.");
  }
};
