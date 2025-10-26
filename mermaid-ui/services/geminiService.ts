// In your services file, e.g., diagramService.ts or geminiService.ts

export const generateDiagram = async (prompt: string, graphType: string): Promise<string> => {
    try {
        const response = await fetch('http://localhost:8008/api/agent/generate-agent-diagram', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            // FIX: Change 'prompt' to 'graph_input' to match the API's expectation
            body: JSON.stringify({
                graph_input: prompt, // The key is now correct
                graph_type: graphType,
                session_id: ""
            }),
        });

        if (!response.ok) {
            // This part is good, it helps in debugging by showing the server's error message
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to generate diagram'); // Often the error is in `errorData.detail` for FastAPI
        }

        const data = await response.json();
        return data.graph_code;
    } catch (error) {
        console.error('Error generating diagram:', error);
        throw error;
    }
};