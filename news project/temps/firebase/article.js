import { initializeApp } from "https://www.gstatic.com/firebasejs/10.7.2/firebase-app.js";
import { getFirestore, collection, addDoc } from "https://www.gstatic.com/firebasejs/10.7.2/firebase-firestore.js";

const firebaseConfig = { /* Your Firebase Config */ };
const app = initializeApp(firebaseConfig);
const firestore = getFirestore(app);

document.getElementById('logoutBtn').addEventListener('click', () => {
    localStorage.removeItem('isLoggedIn');
    window.location.href = 'index.html';
});



    const form = document.getElementById('articleForm');
    const featuredImageInput = document.getElementById('featuredImage');
    const uploadStatus = document.getElementById('uploadStatus');
    let featuredImageBase64 = '';

    // Convert image to Base64
    function convertImageToBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(reader.result);
            reader.onerror = reject;
            reader.readAsDataURL(file);
        });
    }

    form.addEventListener('submit', async function (e) {
        e.preventDefault();

        // Validate and convert featured image
        const file = featuredImageInput.files[0];
        if (!file) {
            uploadStatus.textContent = "Please select a featured image.";
            return;
        }

        uploadStatus.textContent = "Processing image...";
        try {
            featuredImageBase64 = await convertImageToBase64(file);
            uploadStatus.textContent = "Image processed successfully!";
        } catch (error) {
            uploadStatus.textContent = "Failed to process image.";
            console.error(error);
            return;
        }

        const delta = quill.getContents();
        const content = delta.ops.map((op) => {
            if (op.insert.image) {
                return { type: "image", value: op.insert.image };
            } else if (typeof op.insert === "string") {
                const style = {};
                if (op.attributes) {
                    if (op.attributes.bold) style.fontWeight = "bold";
                    if (op.attributes.italic) style.fontStyle = "italic";
                    if (op.attributes.color) style.color = op.attributes.color;
                    if (op.attributes.size) {
                        const sizeMap = {
                            small: 12,
                            normal: 14,
                            large: 18,
                            huge: 24
                        };
                        style.fontSize = sizeMap[op.attributes.size] || 14;
                    }
                }
                return { type: "text", value: op.insert, style };
            }
            return null;
        }).filter(Boolean);

        const articleData = {
            title: document.getElementById("title").value,
            slug: document.getElementById("slug").value,
            category: document.getElementById("category").value,
            tags: document.getElementById("tags").value.split(',').map(tag => tag.trim()),
            excerpt: document.getElementById("excerpt").value,
            status: document.getElementById("status").value,
            featuredImage: featuredImageBase64,
            publishDate: new Date(document.getElementById("publishDate").value).toISOString(),
            author: document.getElementById("author").value,
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString(),
            content
        };


        try {
            await addDoc(collection(firestore, "articles"), {
                title: document.getElementById("title").value,
                slug: document.getElementById("slug").value,
                category: document.getElementById("category").value,
                tags: document.getElementById("tags").value.split(',').map(tag => tag.trim()),
                excerpt: document.getElementById("excerpt").value,
                status: document.getElementById("status").value,
                featuredImage: featuredImageBase64,
                publishDate: new Date(document.getElementById("publishDate").value).toISOString(),
                author: document.getElementById("author").value,
                createdAt: new Date().toISOString(),
                updatedAt: new Date().toISOString(),
                content
            })
        } catch (error) {
            console.log(error);

        }
        console.log(articleData); // Replace with your save logic
        alert("Article prepared successfully!");
        form.reset();
        quill.setContents([]);
    });

