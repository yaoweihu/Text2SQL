import re
from openai import OpenAI


MERMAID_PROMPT = """
Based on the following database schema, generate ONLY the Mermaid diagram code enclosed within triple backticks with `mermaid` specified. Do NOT include any other text or explanation.

{mschema}

Mermaid:
```mermaid
""".strip()


def generate_mermaid_diagram(mschema: str):
    client = OpenAI()
    response = client.responses.create(
        model="gpt-4.1",
        input=MERMAID_PROMPT.format(mschema=mschema)
    )
    output = response.output[0].content[0].text
    
    for _ in range(3):
        try:
            pattern = r"```mermaid\n(.*?)```"
            match = re.search(pattern, output, re.DOTALL)
            mermaid_content = match.group(1)
            return mermaid_content
        except Exception as e:
            pass


def create_interactive_mermaid(mermaid_code: str) -> str:
    """Create interactive Mermaid diagram HTML"""
    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/mermaid/10.4.0/mermaid.min.js"></script>
        <style>
            #mermaid-container {{
                width: 100%;
                height: 500px;
                overflow: hidden;
                border: 2px solid #e1e5e9;
                border-radius: 10px;
                background: #ffffff;
                position: relative;
            }}
            
            #mermaid-diagram {{
                width: 100%;
                height: 100%;
                cursor: grab;
                transform-origin: 0 0;
                transition: transform 0.3s ease;
            }}
            
            #mermaid-diagram:active {{
                cursor: grabbing;
            }}
            
            .controls {{
                position: absolute;
                top: 10px;
                right: 10px;
                z-index: 1000;
                background: rgba(255, 255, 255, 0.9);
                padding: 8px;
                border-radius: 5px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.2);
            }}
            
            .control-btn {{
                margin: 2px;
                padding: 8px 12px;
                background: #f0f2f6;
                border: 1px solid #d1d5db;
                border-radius: 4px;
                cursor: pointer;
                font-size: 14px;
                transition: background 0.2s;
            }}
            
            .control-btn:hover {{
                background: #e5e7eb;
            }}
            
            .control-btn:active {{
                background: #d1d5db;
            }}
            
            .mermaid {{
                font-family: Arial, sans-serif;
            }}
            
            .zoom-info {{
                position: absolute;
                bottom: 10px;
                left: 10px;
                background: rgba(0,0,0,0.7);
                color: white;
                padding: 5px 10px;
                border-radius: 3px;
                font-size: 12px;
                z-index: 1000;
            }}
        </style>
    </head>
    <body>
        <div id="mermaid-container">
            <div class="controls">
                <button class="control-btn" onclick="zoomIn()" title="Zoom In">🔍+</button>
                <button class="control-btn" onclick="zoomOut()" title="Zoom Out">🔍-</button>
                <button class="control-btn" onclick="resetZoom()" title="Reset">⟲</button>
            </div>
            <div class="zoom-info" id="zoom-info">Zoom: 100%</div>
            <div id="mermaid-diagram">
                <div class="mermaid" id="diagram-content">
{mermaid_code}
                </div>
            </div>
        </div>
        
        <script>
            // Global variables
            let currentZoom = 1;
            let currentX = 0;
            let currentY = 0;
            let isDragging = false;
            let dragStartX = 0;
            let dragStartY = 0;
            let startX = 0;
            let startY = 0;
            
            // Initialize Mermaid
            mermaid.initialize({{
                startOnLoad: true,
                theme: 'default',
                themeVariables: {{
                    primaryColor: '#ff6b6b',
                    primaryTextColor: '#333',
                    primaryBorderColor: '#ff4757',
                    lineColor: '#5f6368',
                    secondaryColor: '#f1f3f4',
                    tertiaryColor: '#ffffff'
                }}
            }});
            
            // Wait for Mermaid rendering to complete before setting up interaction
            setTimeout(initializeInteraction, 1500);
            
            function initializeInteraction() {{
                const diagram = document.getElementById('mermaid-diagram');
                const container = document.getElementById('mermaid-container');
                
                // Mouse down event
                diagram.addEventListener('mousedown', function(e) {{
                    if (e.target.closest('.controls')) return; // Ignore control buttons
                    
                    isDragging = true;
                    dragStartX = e.clientX;
                    dragStartY = e.clientY;
                    startX = currentX;
                    startY = currentY;
                    diagram.style.cursor = 'grabbing';
                    e.preventDefault();
                }});
                
                // Mouse move event
                document.addEventListener('mousemove', function(e) {{
                    if (!isDragging) return;
                    
                    const deltaX = e.clientX - dragStartX;
                    const deltaY = e.clientY - dragStartY;
                    
                    currentX = startX + deltaX;
                    currentY = startY + deltaY;
                    
                    updateTransform();
                }});
                
                // Mouse up event
                document.addEventListener('mouseup', function(e) {{
                    if (isDragging) {{
                        isDragging = false;
                        diagram.style.cursor = 'grab';
                    }}
                }});
                
                // Mouse wheel event
                container.addEventListener('wheel', function(e) {{
                    e.preventDefault();
                    
                    const rect = container.getBoundingClientRect();
                    const centerX = rect.width / 2;
                    const centerY = rect.height / 2;
                    
                    const oldZoom = currentZoom;
                    const zoomFactor = e.deltaY < 0 ? 1.1 : 0.9;
                    currentZoom = Math.max(0.1, Math.min(5, currentZoom * zoomFactor));
                    
                    // Calculate zoom center offset
                    const zoomRatio = currentZoom / oldZoom;
                    currentX = centerX - (centerX - currentX) * zoomRatio;
                    currentY = centerY - (centerY - currentY) * zoomRatio;
                    
                    updateTransform();
                    updateZoomInfo();
                }});
                
                console.log('Interactive features initialized');
            }}
            
            function updateTransform() {{
                const diagram = document.getElementById('mermaid-diagram');
                diagram.style.transform = `translate(${{currentX}}px, ${{currentY}}px) scale(${{currentZoom}})`;
            }}
            
            function updateZoomInfo() {{
                const zoomInfo = document.getElementById('zoom-info');
                zoomInfo.textContent = `Zoom: ${{Math.round(currentZoom * 100)}}%`;
            }}
            
            function zoomIn() {{
                const container = document.getElementById('mermaid-container');
                const rect = container.getBoundingClientRect();
                const centerX = rect.width / 2;
                const centerY = rect.height / 2;
                
                const oldZoom = currentZoom;
                currentZoom = Math.min(5, currentZoom * 1.2);
                
                const zoomRatio = currentZoom / oldZoom;
                currentX = centerX - (centerX - currentX) * zoomRatio;
                currentY = centerY - (centerY - currentY) * zoomRatio;
                
                updateTransform();
                updateZoomInfo();
                console.log('Zoomed in to:', Math.round(currentZoom * 100) + '%');
            }}
            
            function zoomOut() {{
                const container = document.getElementById('mermaid-container');
                const rect = container.getBoundingClientRect();
                const centerX = rect.width / 2;
                const centerY = rect.height / 2;
                
                const oldZoom = currentZoom;
                currentZoom = Math.max(0.1, currentZoom * 0.8);
                
                const zoomRatio = currentZoom / oldZoom;
                currentX = centerX - (centerX - currentX) * zoomRatio;
                currentY = centerY - (centerY - currentY) * zoomRatio;
                
                updateTransform();
                updateZoomInfo();
                console.log('Zoomed out to:', Math.round(currentZoom * 100) + '%');
            }}
            
            function resetZoom() {{
                currentZoom = 1;
                currentX = 0;
                currentY = 0;
                updateTransform();
                updateZoomInfo();
                console.log('Reset view');
            }}
            
            // Initialize zoom info display
            updateZoomInfo();
        </script>
    </body>
    </html>
    """
    return html_template