import React, { useState, useCallback } from 'react';
import { generateDiagram } from '../services/geminiService'
import Spinner from './Spinner';
import { ImageIcon, SparklesIcon } from './Icon';
import MermaidDiagram from './MermaidDiagram'; // Import the new component

const DiagramGenerator: React.FC = () => {
    const [prompt, setPrompt] = useState<string>('');
    const [graphCode, setGraphCode] = useState<string | null>(null);
    const [isLoading, setIsLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);
    const [graphType, setGraphType] = useState<string>('flowchart');

    const handleGenerateDiagram = useCallback(async () => {
        if (!prompt.trim()) {
            setError('Please enter a prompt to generate a diagram.');
            return;
        }
        setIsLoading(true);
        setError(null);
        setGraphCode(null);

        try {
            const code = await generateDiagram(prompt, graphType);
            setGraphCode(code);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'An unexpected error occurred.');
        } finally {
            setIsLoading(false);
        }
    }, [prompt, graphType]);

    return (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 h-full">
            {/* Input Section */}
            <div className="flex flex-col bg-slate-800/50 rounded-2xl p-6 shadow-2xl ring-1 ring-slate-700">
                <h2 className="text-2xl font-bold text-cyan-400 mb-4 flex items-center">
                    <SparklesIcon className="w-6 h-6 mr-2" />
                    Describe your Diagram
                </h2>
                <p className="text-slate-400 mb-6">
                    Enter a detailed description of the diagram you want to create.
                </p>
                <div className="mb-4">
                    <label htmlFor="graphType" className="block text-sm font-medium text-slate-300 mb-2">
                        Graph Type
                    </label>
                    <select
                        id="graphType"
                        value={graphType}
                        onChange={(e) => setGraphType(e.target.value)}
                        className="w-full p-2 bg-slate-900 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:outline-none text-slate-200"
                        disabled={isLoading}
                    >
                        <option value="flowchart">Flowchart</option>
                        <option value="sequence diagram">Sequence Diagram</option>
                        <option value="entity relationship">ER Diagram</option>
                        <option value="class diagram">Class Diagram</option>
                        <option value="state diagram">State Diagram</option>
                         <option value="requirement diagram">Requirement Diagram</option>
                         <option value="c4 diagram">C4 Diagram</option>
                         
                    </select>
                </div>
                <div className="flex-grow flex flex-col">
                    <textarea
                        value={prompt}
                        onChange={(e) => setPrompt(e.target.value)}
                        placeholder="e.g., A flowchart for a user login process"
                        className="w-full flex-grow p-4 bg-slate-900 border border-slate-700 rounded-lg focus:ring-2 focus:ring-cyan-500 focus:outline-none transition-all duration-300 resize-none text-slate-200 placeholder-slate-500"
                        rows={10}
                        disabled={isLoading}
                    />
                </div>
                <button
                    onClick={handleGenerateDiagram}
                    disabled={isLoading || !prompt.trim()}
                    className="mt-6 w-full flex justify-center items-center gap-2 bg-cyan-600 hover:bg-cyan-500 disabled:bg-slate-700 disabled:cursor-not-allowed text-white font-bold py-3 px-4 rounded-lg transition-all duration-300 transform hover:scale-105 disabled:scale-100 shadow-lg shadow-cyan-600/20"
                >
                    {isLoading ? (
                        <>
                            <Spinner />
                            Generating...
                        </>
                    ) : (
                        <>
                            <SparklesIcon className="w-5 h-5" />
                            Generate Diagram
                        </>
                    )}
                </button>
                {error && <p className="text-red-400 mt-4 text-center">{error}</p>}
            </div>

            {/* Output Section */}
            <div className="flex flex-col items-center justify-center bg-slate-800/50 rounded-2xl p-6 shadow-2xl ring-1 ring-slate-700 aspect-square">
                {isLoading && (
                    <div className="text-center">
                        <Spinner className="w-12 h-12 text-cyan-500" />
                        <p className="mt-4 text-slate-400">Conjuring your vision...</p>
                    </div>
                )}
                {!isLoading && !graphCode && (
                    <div className="text-center text-slate-500">
                        <ImageIcon className="w-24 h-24 mx-auto" />
                        <h3 className="mt-4 text-xl font-semibold">Diagram Output</h3>
                        <p className="mt-1">Your generated diagram will appear here.</p>
                    </div>
                )}
                {graphCode && (
                    <div className="w-full h-full rounded-lg overflow-hidden transition-opacity duration-500 animate-[fadeIn_0.5s_ease-in-out]">
                       <MermaidDiagram chart={graphCode} />
                    </div>
                )}
            </div>
        </div>
    );
};

export default DiagramGenerator;