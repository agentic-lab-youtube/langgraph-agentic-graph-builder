import React, { useEffect, useRef } from 'react';
import Panzoom from '@panzoom/panzoom';

// Define the type for the Mermaid API
type MermaidApi = {
  initialize(config: any): void;
  render(id: string, text: string, container?: Element): Promise<{ svg: string }>;
};

interface MermaidDiagramProps {
    chart: string;
}

const MermaidDiagram: React.FC<MermaidDiagramProps> = ({ chart }) => {
    const svgContainerRef = useRef<HTMLDivElement>(null);
    // Use a ref to hold the Panzoom instance
    const panzoomInstanceRef = useRef<ReturnType<typeof Panzoom> | null>(null);

    useEffect(() => {
        if (chart && svgContainerRef.current) {
            // Dynamically import mermaid to ensure it runs only on the client
            import('mermaid').then((mermaid) => {
                const mermaidAPI = mermaid.default as MermaidApi;
                mermaidAPI.initialize({ startOnLoad: false, theme: 'dark' });

                const id = `mermaid-graph-${Date.now()}`;

                // Render the diagram to get the SVG string
                mermaidAPI.render(id, chart).then(({ svg }) => {
                    const container = svgContainerRef.current;
                    if (!container) return;

                    // 1. Parse the SVG string into a DOM element
                    const parser = new DOMParser();
                    const svgDoc = parser.parseFromString(svg, "image/svg+xml");
                    const svgElement = svgDoc.getElementsByTagName("svg")[0];

                    // 2. Make the SVG responsive
                    // Remove the hardcoded width and height attributes
                    svgElement.removeAttribute('height');
                    svgElement.removeAttribute('width');
                    // Set style to fill its container
                    svgElement.style.width = '100%';
                    svgElement.style.height = '100%';
                    svgElement.style.maxWidth = '100%';
                    svgElement.style.maxHeight = '100%';


                    // 3. Clear the container and append the modified SVG
                    container.innerHTML = '';
                    container.appendChild(svgElement);

                    // 4. Initialize Panzoom
                    panzoomInstanceRef.current = Panzoom(svgElement, {
                        canvas: true, // Recommended for SVG
                        minScale: 0.5,
                        maxScale: 4,
                    });

                    // You can also listen for zoom events
                    svgElement.parentElement?.addEventListener('wheel', (event) => {
                        if (panzoomInstanceRef.current) {
                            panzoomInstanceRef.current.zoomWithWheel(event);
                        }
                    });

                }).catch(err => {
                    console.error("Mermaid rendering error:", err);
                });
            });
        }

        // 5. Cleanup function
        // This is crucial to prevent memory leaks when the component unmounts
        return () => {
            if (panzoomInstanceRef.current) {
                panzoomInstanceRef.current.destroy();
                panzoomInstanceRef.current = null;
            }
        };

    }, [chart]); // Rerun this effect when the chart code changes

    // The parent container needs to have a defined size for the SVG's 100% height/width to work.
    // Your existing Tailwind classes `aspect-square` on the parent div handle this perfectly.
    return (
        <div ref={svgContainerRef} className="w-full h-full cursor-grab" />
    );
};

export default MermaidDiagram;