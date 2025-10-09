/**
 * Draws the bounding boxes and image for XRAI. 
 * Just needs a HTML Element for a container (with position:relative;) 
 * and ofc the AI data and image URL
* @param {HTMLElement} container
* @param {{file:string,results:{speed:any,predictions:{name:string,class:number,confidence:number,box:{x1:number,x2:number,y1:number,y2:number}}[]}[]}} xraiJson 
* @param {string} imgSrc the URL for the x-ray image 
* @param {{hoverBoxCb:(idx:number)=>any}} callbacks
*/
function xraiImg(container, xraiJson, imgSrc, callbacks) {
    // wrapper that shrinks to the image’s natural size
    const wrapper = document.createElement("div");
    wrapper.className = "relative inline-block";
    container.appendChild(wrapper);

    // img
    const imgElement = document.createElement("img");
    imgElement.className = "block max-w-full h-auto";
    imgElement.src = imgSrc;
    wrapper.appendChild(imgElement);

    // canvas
    const canvas = document.createElement("canvas");
    canvas.className = "absolute inset-0 pointer-events-auto";
    wrapper.appendChild(canvas);

    // hover tag
    const hoverTag = document.createElement("div");
    hoverTag.className = "absolute bg-black text-white text-xs px-2 py-1 rounded pointer-events-none opacity-0 transition-opacity";
    wrapper.appendChild(hoverTag);

    let boxes = [];
    const ctx = canvas.getContext('2d');

    let highlightIndex = -1; // new state

    const drawBoxes = () => {
        canvas.width = imgElement.clientWidth;
        canvas.height = imgElement.clientHeight;
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        const trueWidth = imgElement.naturalWidth;
        const trueHeight = imgElement.naturalHeight;

        // yea this got really messy bc of different pages having different info
        // try clean up later
        boxes = (
            xraiJson.results?.[0]?.predictions 
            || xraiJson.prediction[0] 
            || []).map((pred, i) => {
            
            const { x1, y1, x2, y2 } = pred.box;
            const x1Rel = x1 / trueWidth;
            const y1Rel = y1 / trueHeight;
            const x2Rel = x2 / trueWidth;
            const y2Rel = y2 / trueHeight;

            const drawX1 = x1Rel * canvas.width;
            const drawY1 = y1Rel * canvas.height;
            const drawX2 = x2Rel * canvas.width;
            const drawY2 = y2Rel * canvas.height;

            ctx.strokeStyle = (i === highlightIndex) ? "lime" : "red";
            ctx.lineWidth = (i === highlightIndex) ? 3 : 2;
            ctx.strokeRect(drawX1, drawY1, drawX2 - drawX1, drawY2 - drawY1);

            return { ...pred, drawX1, drawY1, boxWidth: drawX2 - drawX1, boxHeight: drawY2 - drawY1 };
        });
    };


    imgElement.onload = drawBoxes;
    const observer = new ResizeObserver(drawBoxes);
    observer.observe(imgElement);

    // onhover: add tag with the break 'name' (e.g., "humerus fracture") while 
    // cursor is inside bounding box
    canvas.addEventListener('mousemove', (e) => {
        const rect = canvas.getBoundingClientRect();
        const mouseX = e.clientX - rect.left;
        const mouseY = e.clientY - rect.top;

        let found = false;
        boxes.forEach((b, i) => {
            if (mouseX >= b.drawX1 && mouseX <= b.drawX1 + b.boxWidth &&
                mouseY >= b.drawY1 && mouseY <= b.drawY1 + b.boxHeight) {

                canvas.style.cursor = 'pointer';
                const confPercent = (b.confidence * 100).toFixed(1);
                hoverTag.textContent = `${i + 1}: ${b.name} (${confPercent}% confidence)`;
                hoverTag.style.opacity = '1';
                hoverTag.style.position = 'fixed';

                const padding = 8;
                const tagRect = hoverTag.getBoundingClientRect();
                const screenW = window.innerWidth;
                const screenH = window.innerHeight;

                let left = e.clientX + padding;
                let top = e.clientY + padding;

                if (left + tagRect.width > screenW) left = e.clientX - tagRect.width - padding;
                if (top + tagRect.height > screenH) top = e.clientY - tagRect.height - padding;

                hoverTag.style.left = left + 'px';
                hoverTag.style.top = top + 'px';

                highlightIndex = i;  // <-- set the highlight here
                drawBoxes();         // redraw immediately

                found = true;
                if (typeof callbacks.hoverBoxCb === "function") callbacks.hoverBoxCb(i);
            }
        });

        if (!found) {
            canvas.style.cursor = 'default';
            hoverTag.style.opacity = '0';
            highlightIndex = -1;  // reset highlight
            drawBoxes();          // redraw
            if (typeof callbacks.hoverBoxCb === "function") callbacks.hoverBoxCb(-1);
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

    return { canvas, hoverTag, getBoxes: () => boxes, highlightBox };

    function highlightBox(idx) {
        highlightIndex = idx;
        drawBoxes();
        if (idx >= 0) {
            const b = boxes[idx];
            const confPercent = (b.confidence * 100).toFixed(1);
            hoverTag.textContent = `${b.name} (${confPercent}% confidence)`;
            hoverTag.style.opacity = "1";
            hoverTag.style.position = "fixed";
            // position hoverTag near box
            const rect = canvas.getBoundingClientRect();
            let left = rect.left + b.drawX1 + 8;
            let top = rect.top + b.drawY1 + 8;
            hoverTag.style.left = left + "px";
            hoverTag.style.top = top + "px";
        } else {
            hoverTag.style.opacity = "0";
        }
    }
}