/**
 * Draws the bounding boxes and image for XRAI. 
 * Just needs a HTML Element for a container (with position:relative;) 
 * and ofc the AI data and image URL
* @param {HTMLElement} container
* @param {{file:string,results:{speed:any,predictions:{name:string,class:number,confidence:number,box:{x1:number,x2:number,y1:number,y2:number}}[]}[]}} xraiJson 
* @param {string} imgSrc the URL for the x-ray image 
*/
function xraiImg(container, xraiJson, imgSrc) {
    // create img
    const imgElement = document.createElement("img");
    imgElement.className = "w-full h-full block";
    imgElement.src = imgSrc;
    container.appendChild(imgElement);

    // create canvas (for drawing bounding boxes)
    /** @type {HTMLCanvasElement} */
    const canvas = document.createElement("canvas");
    canvas.className = "absolute inset-0 w-full h-full pointer-events-auto";
    container.appendChild(canvas);
    
    // hover tag (when mouse over a bounding box)
    const hoverTag = document.createElement("div");
    hoverTag.className = "absolute bg-black text-white text-xs px-2 py-1 rounded pointer-events-none opacity-0 transition-opacity";
    container.appendChild(hoverTag);

    let boxes = [];
    const ctx = canvas.getContext('2d');

    const drawBoxes = () => {
        const rect = imgElement.getBoundingClientRect();
        canvas.width = rect.width;
        canvas.height = rect.height;
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        const trueWidth = imgElement.naturalWidth;
        const trueHeight = imgElement.naturalHeight;

        boxes = xraiJson.results[0].predictions.map(pred => {
            const { x1, y1, x2, y2 } = pred.box;
            const x1Rel = x1 / trueWidth;
            const y1Rel = y1 / trueHeight;
            const x2Rel = x2 / trueWidth;
            const y2Rel = y2 / trueHeight;

            const drawX1 = x1Rel * canvas.width + 1.5;
            const drawY1 = y1Rel * canvas.height + 1.5;
            const drawX2 = x2Rel * canvas.width - 1.5;
            const drawY2 = y2Rel * canvas.height - 1.5;
            const boxWidth = drawX2 - drawX1;
            const boxHeight = drawY2 - drawY1;

            ctx.strokeStyle = 'red';
            ctx.lineWidth = 3;
            ctx.strokeRect(drawX1, drawY1, boxWidth, boxHeight);

            return { ...pred, drawX1, drawY1, boxWidth, boxHeight };
        });
    };

    // draw boxes once image loads, and redraw on size changes
    imgElement.onload = drawBoxes;
    const observer = new ResizeObserver(drawBoxes);
    observer.observe(imgElement);

    // onhover: add tag with the break 'name' (e.g., "humerus fracture") while 
    // cursor is inside bounding box
    canvas.addEventListener('mousemove', (e) => {
        const rect = canvas.getBoundingClientRect();
        const containerRect = container.getBoundingClientRect();
        const mouseX = e.clientX - rect.left;
        const mouseY = e.clientY - rect.top;

        let found = false;
        boxes.forEach((b) => {
            if (
                mouseX >= b.drawX1 &&
                mouseX <= b.drawX1 + b.boxWidth &&
                mouseY >= b.drawY1 &&
                mouseY <= b.drawY1 + b.boxHeight
            ) {
                canvas.style.cursor = 'pointer';
                hoverTag.textContent = b.name;
                hoverTag.style.opacity = '1';

                hoverTag.style.left = (e.clientX - containerRect.left + 8) + 'px';
                hoverTag.style.top = (e.clientY - containerRect.top + 8) + 'px';
                found = true;
            }
        });

        if (!found) {
            canvas.style.cursor = 'default';
            hoverTag.style.opacity = '0';
        }
    });

    // onclick in bounding box: maybe show a popup or something idk?
    canvas.addEventListener('click', e => {
        const rect = canvas.getBoundingClientRect();
        const mouseX = e.clientX - rect.left;
        const mouseY = e.clientY - rect.top;

        const clicked = boxes.find(b =>
            mouseX >= b.drawX1 &&
            mouseX <= b.drawX1 + b.boxWidth &&
            mouseY >= b.drawY1 &&
            mouseY <= b.drawY1 + b.boxHeight
        );

        if (clicked) {
            console.log('Clicked box:', clicked.name, clicked.box);
        }
    });
}