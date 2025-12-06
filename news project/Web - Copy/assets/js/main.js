
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.7.2/firebase-app.js";
import { getFirestore, collection, addDoc } from "https://www.gstatic.com/firebasejs/10.7.2/firebase-firestore.js";

const firebaseConfig = {
    apiKey: "AIzaSyClY1nI3WSYzWZRjzzuQfp2c6SqS2Kgh7s",
    authDomain: "newsapp-sevenhillscyberwall.firebaseapp.com",
    projectId: "newsapp-sevenhillscyberwall",
    storageBucket: "newsapp-sevenhillscyberwall.appspot.com",
    messagingSenderId: "281975642371",
    appId: "1:281975642371:web:02bbbaeb0c63747ad93136",
    measurementId: "G-8K011Y290C"
};

const app = initializeApp(firebaseConfig);
const firestore = getFirestore(app);

document.addEventListener("DOMContentLoaded", function () {
    const quill = new Quill('#editor', { theme: 'snow' });
    const form = document.getElementById('articleForm');

    form.addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitButton = form.querySelector('.submit-btn');
        submitButton.disabled = true;
        submitButton.textContent = "Saving...";

        const title = document.getElementById("title").value.trim();
        const slug = document.getElementById("slug").value.trim();
        const category = document.getElementById("category").value.trim();
        const tags = document.getElementById("tags").value.trim();
        const excerpt = document.getElementById("excerpt").value.trim();
        const status = document.getElementById("status").value.trim();
        const readTime = document.getElementById("readTime").value.trim();
        const file = document.getElementById("featuredImage").files[0];

        if (!title || !slug || !category || !tags || !excerpt || !status || !readTime || !file) {
            document.getElementById("errorMessage").textContent = "Please fill all fields.";
            submitButton.disabled = false;
            submitButton.textContent = "Save Article";
            return;
        }

        try {
            const reader = new FileReader();
            reader.readAsDataURL(file);
            reader.onload = async function () {
                const featuredImageBase64 = reader.result;
                const content = quill.getContents().ops.map(op => op.insert).join("");

                const articleData = {
                    title, slug, category, tags: tags.split(',').map(tag => tag.trim()),
                    excerpt, status, featuredImage: featuredImageBase64,
                    publishDate: new Date().toISOString(), author: localStorage.getItem("name") ?? 'Anonymous',
                    createdAt: new Date().toISOString(), updatedAt: new Date().toISOString(),
                    content, readTime: parseInt(readTime),
                };

                const docRef = await addDoc(collection(firestore, "articles"), articleData);

                await addDoc(collection(firestore, "articleSearch"), {
                    articleId: docRef.id,
                    title: articleData.title,
                    category: articleData.category,
                    featuredImage: articleData.featuredImage,
                    searchKeywords: generateSearchKeywords(articleData.title),
                    createdAt: new Date().toISOString(),
                });

                alert("Article saved successfully!");
                form.reset();
                quill.setContents([]);
            };
        } catch (error) {
            console.error("Error:", error);
        } finally {
            submitButton.disabled = false;
            submitButton.textContent = "Save Article";
        }
    });

    document.getElementById('logoutBtn').addEventListener('click', function () {
        localStorage.clear();
        window.location.href = 'index.html';
    });
});

function generateSearchKeywords(title) {
    return title.toLowerCase().split(" ").slice(0, 5);
}
