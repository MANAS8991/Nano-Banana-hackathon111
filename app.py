import streamlit as st
import google.generativeai as genai
from PIL import Image
import io
import base64
import zipfile
from datetime import datetime
import json

# Page config
st.set_page_config(
    page_title="RetailVision - AI Product Photography Studio",
    page_icon="📸",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 10px;
    color: white;
    text-align: center;
    margin-bottom: 2rem;
}
.feature-card {
    background: #f8f9fa;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #667eea;
    margin: 0.5rem 0;
}
.success-box {
    background: #d4edda;
    border: 1px solid #c3e6cb;
    padding: 1rem;
    border-radius: 5px;
    color: #155724;
}
.upload-section {
    background: #f8f9fa;
    padding: 1.5rem;
    border-radius: 8px;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>📸 RetailVision</h1>
    <h3>AI-Powered Product Photography Studio</h3>
    <p>Transform your product photos into professional e-commerce images instantly</p>
</div>
""", unsafe_allow_html=True)

# Initialize session state
if 'generated_images' not in st.session_state:
    st.session_state.generated_images = []

# Helper function to extract images from response
def extract_images_from_response(response):
    """Extract images from Gemini response"""
    images = []
    try:
        if hasattr(response, 'candidates') and response.candidates:
            for candidate in response.candidates:
                if hasattr(candidate, 'content') and candidate.content:
                    if hasattr(candidate.content, 'parts') and candidate.content.parts:
                        for part in candidate.content.parts:
                            if hasattr(part, 'inline_data') and part.inline_data:
                                if hasattr(part.inline_data, 'data') and part.inline_data.data:
                                    try:
                                        image = Image.open(io.BytesIO(part.inline_data.data))
                                        images.append(image)
                                    except Exception as e:
                                        st.error(f"Error opening image: {e}")
        # Alternative response structure
        elif hasattr(response, 'parts') and response.parts:
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data:
                    if hasattr(part.inline_data, 'data') and part.inline_data.data:
                        try:
                            image = Image.open(io.BytesIO(part.inline_data.data))
                            images.append(image)
                        except Exception as e:
                            st.error(f"Error opening image: {e}")
    except Exception as e:
        st.error(f"Error extracting images: {e}")
    
    return images

# Sidebar for API key and settings
with st.sidebar:
    st.header("🔑 Configuration")
    api_key = st.text_input("Enter your Gemini API Key:", type="password", help="Get your API key from Google AI Studio")
    
    st.header("⚙️ Generation Settings")
    num_variants = st.slider("Number of variants", 1, 4, 2)
    image_style = st.selectbox("Photography Style", [
        "Professional Product Photography",
        "Lifestyle Photography",
        "Minimalist Studio",
        "Luxury Premium",
        "Social Media Ready"
    ])

# Main content
if not api_key:
    st.warning("⚠️ Please enter your Gemini API key in the sidebar to get started.")
    st.info("💡 You can get your free API key from [Google AI Studio](https://aistudio.google.com/app/apikey)")
    
    # Show features while waiting for API key
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h4>🎯 Key Features</h4>
            <ul>
                <li>Transform basic product shots</li>
                <li>Generate multiple style variants</li>
                <li>Maintain product accuracy</li>
                <li>Professional backgrounds</li>
                <li>Custom model integration</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h4>💼 Perfect For</h4>
            <ul>
                <li>E-commerce businesses</li>
                <li>Fashion retailers</li>
                <li>Marketing agencies</li>
                <li>Social media managers</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
else:
    # Configure Gemini
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # File upload sections
        st.header("📤 Upload Your Images")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="upload-section">
                <h4>🛍️ Product Images</h4>
                <p>Upload your product photos (clothing, accessories, etc.)</p>
            </div>
            """, unsafe_allow_html=True)
            
            product_files = st.file_uploader(
                "Choose product images", 
                accept_multiple_files=True, 
                type=['png', 'jpg', 'jpeg'],
                key="product_uploader",
                help="Upload product images to be styled"
            )
        
        with col2:
            st.markdown("""
            <div class="upload-section">
                <h4>👤 Model/User Images</h4>
                <p>Upload model or user images (optional)</p>
            </div>
            """, unsafe_allow_html=True)
            
            user_files = st.file_uploader(
                "Choose model/user images", 
                accept_multiple_files=True, 
                type=['png', 'jpg', 'jpeg'],
                key="user_uploader",
                help="Upload model or user images for lifestyle shots"
            )
        
        # Display uploaded images
        if product_files or user_files:
            st.subheader("📋 Uploaded Images")
            
            if product_files:
                st.write("**Product Images:**")
                cols = st.columns(min(len(product_files), 4))
                for i, file in enumerate(product_files):
                    with cols[i % 4]:
                        image = Image.open(file)
                        st.image(image, caption=f"Product: {file.name}", width='stretch')
            
            if user_files:
                st.write("**Model/User Images:**")
                cols = st.columns(min(len(user_files), 4))
                for i, file in enumerate(user_files):
                    with cols[i % 4]:
                        image = Image.open(file)
                        st.image(image, caption=f"Model: {file.name}", width='stretch')
        
        # Style Configuration
        st.header("🎨 Configure Your Photo Shoot")
        
        col1, col2 = st.columns(2)
        
        with col1:
            background_type = st.selectbox("Background Setting", [
                "Clean studio background",
                "Modern living room",
                "Stylish kitchen",
                "Office workspace",
                "Outdoor natural setting",
                "Luxury hotel room",
                "Minimalist white space",
                "Industrial loft",
                "Fashion runway",
                "Urban street"
            ])
        
        with col2:
            lighting_style = st.selectbox("Lighting Style", [
                "Soft natural lighting",
                "Professional studio lighting",
                "Golden hour warm light",
                "Dramatic accent lighting",
                "Bright daylight",
                "Moody atmospheric lighting",
                "Fashion photography lighting",
                "Editorial lighting"
            ])
        
        # Custom prompt section
        st.header("✍️ Custom Instructions")
        custom_prompt = st.text_area(
            "Describe your vision:", 
            placeholder="""Examples:
• "Make the model sit on a luxury hotel room with this t-shirt"
• "Show the shirt from front and back view on the model"
• "Create a casual outdoor scene with the model wearing this jacket"
• "Generate professional headshots with the model wearing this blazer"
• "Show the model in different poses wearing this dress"
            """,
            height=100,
            help="Describe how you want the final image to look"
        )
        
        # Generation mode selection
        generation_mode = st.radio(
            "Choose Generation Mode:",
            ["Product Only", "Product + Model", "Custom Composition"],
            help="Select how you want to combine your images"
        )
        
        # Generate button
        if st.button("🚀 Generate Professional Photos", type="primary"):
            if product_files:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Clear previous results
                st.session_state.generated_images = []
                
                total_combinations = 0
                current_combination = 0
                
                # Calculate total combinations
                if generation_mode == "Product Only":
                    total_combinations = len(product_files) * num_variants
                elif generation_mode == "Product + Model" and user_files:
                    total_combinations = len(product_files) * len(user_files) * num_variants
                elif generation_mode == "Custom Composition":
                    total_combinations = max(len(product_files), 1) * num_variants
                
                try:
                    if generation_mode == "Product Only":
                        # Generate product-only images
                        for product_file in product_files:
                            product_image = Image.open(product_file)
                            
                            for variant in range(num_variants):
                                current_combination += 1
                                status_text.text(f"Generating variant {variant + 1} for {product_file.name}...")
                                progress_bar.progress(current_combination / total_combinations)
                                
                                # Create prompt
                                prompt = f"""
                                Create a professional {image_style.lower()} image using this product.
                                
                                Settings:
                                - Background: {background_type}
                                - Lighting: {lighting_style}
                                - Style: {image_style}
                                
                                {f"Custom instructions: {custom_prompt}" if custom_prompt else ""}
                                
                                Requirements:
                                - Maintain exact product appearance, colors, and details
                                - Create high-end, professional e-commerce quality
                                - Ensure product is the main focus
                                - Use appropriate shadows and reflections
                                - Make it suitable for online retail
                                
                                Generate variant {variant + 1} with unique composition.
                                """
                                
                                response = model.generate_content([prompt, product_image])
                                generated_images = extract_images_from_response(response)
                                
                                for generated_image in generated_images:
                                    st.session_state.generated_images.append({
                                        'image': generated_image,
                                        'filename': f"{product_file.name.split('.')[0]}_variant_{variant + 1}.png",
                                        'type': 'Product Only',
                                        'settings': {
                                            'background': background_type,
                                            'lighting': lighting_style,
                                            'style': image_style,
                                            'custom_prompt': custom_prompt
                                        }
                                    })
                    
                    elif generation_mode == "Product + Model" and user_files:
                        # Generate product + model combinations
                        for product_file in product_files:
                            product_image = Image.open(product_file)
                            
                            for user_file in user_files:
                                user_image = Image.open(user_file)
                                
                                for variant in range(num_variants):
                                    current_combination += 1
                                    status_text.text(f"Combining {product_file.name} with {user_file.name} - variant {variant + 1}...")
                                    progress_bar.progress(current_combination / total_combinations)
                                    
                                    prompt = f"""
                                    Create a professional {image_style.lower()} fashion photo combining these images.
                                    
                                    Task: Take the product from the first image and have the person from the second image wear/use it.
                                    
                                    Settings:
                                    - Background: {background_type}
                                    - Lighting: {lighting_style}
                                    - Style: {image_style}
                                    
                                    {f"Custom instructions: {custom_prompt}" if custom_prompt else ""}
                                    
                                    Requirements:
                                    - Maintain exact product appearance and colors
                                    - Keep person's natural features and proportions
                                    - Create realistic, professional composition
                                    - Ensure proper fit and natural positioning
                                    - Match lighting and shadows appropriately
                                    - Generate high-quality e-commerce standard image
                                    
                                    Variant {variant + 1}: Create a unique pose or angle.
                                    """
                                    
                                    response = model.generate_content([prompt, product_image, user_image])
                                    generated_images = extract_images_from_response(response)
                                    
                                    for generated_image in generated_images:
                                        st.session_state.generated_images.append({
                                            'image': generated_image,
                                            'filename': f"{product_file.name.split('.')[0]}_{user_file.name.split('.')[0]}_variant_{variant + 1}.png",
                                            'type': 'Product + Model',
                                            'settings': {
                                                'background': background_type,
                                                'lighting': lighting_style,
                                                'style': image_style,
                                                'custom_prompt': custom_prompt
                                            }
                                        })
                    
                    elif generation_mode == "Custom Composition":
                        # Generate custom compositions based on prompt
                        images_to_use = []
                        if product_files:
                            images_to_use.extend([Image.open(f) for f in product_files])
                        if user_files:
                            images_to_use.extend([Image.open(f) for f in user_files])
                        
                        for variant in range(num_variants):
                            current_combination += 1
                            status_text.text(f"Creating custom composition - variant {variant + 1}...")
                            progress_bar.progress(current_combination / total_combinations)
                            
                            prompt = f"""
                            Create a professional {image_style.lower()} image based on the provided images and instructions.
                            
                            Settings:
                            - Background: {background_type}
                            - Lighting: {lighting_style}
                            - Style: {image_style}
                            
                            User Instructions: {custom_prompt if custom_prompt else "Create a professional product showcase"}
                            
                            Requirements:
                            - Follow the user's creative vision exactly
                            - Maintain product accuracy and quality
                            - Create professional, high-resolution result
                            - Ensure proper composition and lighting
                            - Generate e-commerce quality image
                            
                            Variant {variant + 1}: Create a unique interpretation of the request.
                            """
                            
                            content = [prompt] + images_to_use
                            response = model.generate_content(content)
                            generated_images = extract_images_from_response(response)
                            
                            for generated_image in generated_images:
                                st.session_state.generated_images.append({
                                    'image': generated_image,
                                    'filename': f"custom_composition_variant_{variant + 1}.png",
                                    'type': 'Custom Composition',
                                    'settings': {
                                        'background': background_type,
                                        'lighting': lighting_style,
                                        'style': image_style,
                                        'custom_prompt': custom_prompt
                                    }
                                })
                    
                    progress_bar.progress(1.0)
                    status_text.text("✅ Generation complete!")
                    
                except Exception as e:
                    st.error(f"❌ Error during generation: {str(e)}")
                    st.info("Please check your API key and try again with fewer images or simpler prompts.")
                    
            else:
                st.warning("⚠️ Please upload at least one product image to generate photos.")
        
        # Display results
        if st.session_state.generated_images:
            st.header("✨ Generated Professional Photos")
            
            # Display images in a grid
            cols_per_row = 3
            for i in range(0, len(st.session_state.generated_images), cols_per_row):
                cols = st.columns(cols_per_row)
                for j, col in enumerate(cols):
                    if i + j < len(st.session_state.generated_images):
                        result = st.session_state.generated_images[i + j]
                        with col:
                            st.image(
                                result['image'], 
                                caption=f"{result['type']} - {result['filename']}", 
                                use_container_width=True
                            )
                            
                            # Download button for individual image
                            img_buffer = io.BytesIO()
                            result['image'].save(img_buffer, format='PNG')
                            img_buffer.seek(0)
                            
                            st.download_button(
                                f"📥 Download",
                                data=img_buffer.getvalue(),
                                file_name=result['filename'],
                                mime="image/png",
                                key=f"download_{i + j}"
                            )
            
            # Bulk download section
            st.subheader("📦 Bulk Download")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📥 Download All Images as ZIP"):
                    # Create ZIP file
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                        for i, result in enumerate(st.session_state.generated_images):
                            img_buffer = io.BytesIO()
                            result['image'].save(img_buffer, format='PNG')
                            img_buffer.seek(0)
                            
                            zip_file.writestr(result['filename'], img_buffer.getvalue())
                        
                        # Add settings file
                        settings_info = {
                            'generation_time': datetime.now().isoformat(),
                            'total_images': len(st.session_state.generated_images),
                            'settings': {
                                'background_type': background_type,
                                'lighting_style': lighting_style,
                                'image_style': image_style,
                                'generation_mode': generation_mode,
                                'custom_prompt': custom_prompt,
                                'num_variants': num_variants
                            }
                        }
                        zip_file.writestr('generation_settings.json', json.dumps(settings_info, indent=2))
                    
                    zip_buffer.seek(0)
                    
                    st.download_button(
                        "📥 Download ZIP",
                        data=zip_buffer.getvalue(),
                        file_name=f"retailvision_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip",
                        mime="application/zip",
                        key="bulk_download"
                    )
            
            with col2:
                # Show statistics
                estimated_savings = len(st.session_state.generated_images) * 75
                st.metric("Images Generated", len(st.session_state.generated_images))
                st.metric("Estimated Cost Savings", f"${estimated_savings}")
            
            # Success message
            st.markdown("""
            <div class="success-box">
                <h4>🎉 Success!</h4>
                <p>Your professional product photos have been generated successfully! Each image maintains product accuracy while creating stunning professional compositions.</p>
            </div>
            """, unsafe_allow_html=True)
                
    except Exception as e:
        st.error(f"❌ Error configuring Gemini API: {str(e)}")
        st.info("Please check your API key and try again.")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>RetailVision - Transform your product photography with AI • Built for Nano Banana Hackathon</p>
    <p>💡 Tips: Use high-quality images • Be specific in custom prompts • Try different generation modes</p>
</div>
""", unsafe_allow_html=True)