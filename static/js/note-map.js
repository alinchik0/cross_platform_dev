document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('graph-container');
    const projectId = container ? container.closest('.map-page').dataset.projectId : null;

    if (!container || !projectId) {
        console.error('Graph container or project ID not found');
        return;
    }

    fetch(`/api/projects/${projectId}/note-graph`)
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            const nodesArray = data.nodes.map(node => ({
                id: node.id,
                label: node.title,
                title: `<b>${node.title}</b><br><small>Category: ${node.category}</small>`,
                color: {
                    background: node.category_color || '#e0e0e0',
                    border: '#333333',
                    highlight: {
                        background: node.category_color || '#e0e0e0',
                        border: '#000000'
                    }
                },
                font: {
                    color: '#333333',
                    face: 'Inter, sans-serif',
                    size: 14
                },
                shape: 'box',
                margin: 10,
                shadow: true
            }));

            const edgesArray = data.links.map(link => ({
                from: link.source,
                to: link.target,
                arrows: 'to',
                smooth: {
                    type: 'continuous',
                    roundness: 0.2
                },
                color: {
                    color: '#848484',
                    highlight: '#b5ead7'
                },
                width: 2
            }));

            const nodes = new vis.DataSet(nodesArray);
            const edges = new vis.DataSet(edgesArray);
            const graphData = { nodes, edges };

            const options = {
                physics: {
                    barnesHut: {
                        gravitationalConstant: -8000,
                        springLength: 200,
                        springConstant: 0.04,
                        damping: 0.09
                    }
                },
                interaction: {
                    hover: true,
                    tooltipDelay: 200
                },
                nodes: {
                    borderWidth: 2,
                    borderWidthSelected: 4
                }
            };

            const network = new vis.Network(container, graphData, options);

            network.on('click', (params) => {
                if (params.nodes.length > 0) {
                    const noteId = params.nodes[0];
                    window.location.href = `/project/${projectId}/note/${noteId}`;
                }
            });
        })
        .catch(error => {
            console.error('Error loading note graph:', error);
            container.innerHTML = `<div class="empty-state"><p>Error loading note map: ${error.message}</p></div>`;
        });
});