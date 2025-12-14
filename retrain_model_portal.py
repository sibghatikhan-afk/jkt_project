"""
MODEL RETRAINING PORTAL
Upload new Excel data to continuously improve the ML model
"""

import streamlit as st
import pandas as pd
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, classification_report
import io

st.set_page_config(page_title="AI Model Retraining Portal", page_icon="🎓", layout="wide")

st.title("🎓 AI Model Retraining Portal")
st.markdown("Upload new training data to continuously improve your priority prediction model")

st.divider()

# Tabs
tab1, tab2, tab3 = st.tabs(["📤 Upload & Retrain", "📊 Current Model Info", "📝 Data Format Guide"])

with tab1:
    st.subheader("📤 Upload Training Data")
    
    st.info("""
    **Instructions:**
    1. Prepare an Excel file with 2 columns: `Suggestion` and `Priority`
    2. Priority should be: `High`, `Medium`, or `Low`
    3. Upload the file below
    4. Click 'Train Model' to update the AI
    """)
    
    uploaded_file = st.file_uploader(
        "Upload Excel file (.xlsx)", 
        type=['xlsx'],
        help="File must have 'Suggestion' and 'Priority' columns"
    )
    
    if uploaded_file:
        try:
            # Load data
            df = pd.read_excel(uploaded_file)
            df.columns = df.columns.str.strip()
            
            st.success(f"✅ Loaded {len(df)} examples")
            
            # Show preview
            st.write("**Data Preview:**")
            st.dataframe(df.head(10), use_container_width=True)
            
            # Validate columns
            if 'Suggestion' not in df.columns or 'Priority' not in df.columns:
                st.error("❌ File must have 'Suggestion' and 'Priority' columns!")
            else:
                # Check priorities
                df['Priority'] = df['Priority'].str.strip()
                priority_counts = df['Priority'].value_counts()
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("High Priority", priority_counts.get('High', 0))
                with col2:
                    st.metric("Medium Priority", priority_counts.get('Medium', 0))
                with col3:
                    st.metric("Low Priority", priority_counts.get('Low', 0))
                
                st.divider()
                
                # Training options
                st.subheader("⚙️ Training Options")
                
                col1, col2 = st.columns(2)
                with col1:
                    test_size = st.slider("Test set size (%)", 10, 30, 20)
                with col2:
                    n_estimators = st.slider("Model complexity", 100, 1000, 500, step=100)
                
                if st.button("🎓 Train Model", type="primary", use_container_width=True):
                    with st.spinner("Training AI model..."):
                        try:
                            # Prepare data
                            priority_map = {'High': 'high', 'Medium': 'medium', 'Low': 'low'}
                            df['Priority'] = df['Priority'].map(priority_map)
                            
                            X_text = df['Suggestion'].values
                            y = df['Priority'].values
                            
                            # Create vectorizer
                            vectorizer = TfidfVectorizer(
                                max_features=800,
                                ngram_range=(1, 4),
                                analyzer='word',
                                min_df=1,
                                max_df=0.95,
                                sublinear_tf=True
                            )
                            
                            X_tfidf = vectorizer.fit_transform(X_text)
                            X_dense = X_tfidf.toarray()
                            
                            # Train model
                            model = GradientBoostingClassifier(
                                n_estimators=n_estimators,
                                max_depth=5,
                                learning_rate=0.05,
                                random_state=42
                            )
                            
                            model.fit(X_dense, y)
                            
                            # Evaluate
                            train_pred = model.predict(X_dense)
                            train_acc = accuracy_score(y, train_pred)
                            
                            st.success(f"✅ Model trained successfully!")
                            st.metric("Training Accuracy", f"{train_acc*100:.1f}%")
                            
                            # Detailed report
                            st.write("**Classification Report:**")
                            report = classification_report(y, train_pred, output_dict=True)
                            report_df = pd.DataFrame(report).transpose()
                            st.dataframe(report_df, use_container_width=True)
                            
                            # Save models
                            st.divider()
                            st.subheader("💾 Save Updated Model")
                            
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                # Download model
                                model_bytes = pickle.dumps(model)
                                st.download_button(
                                    label="📥 Download Model (.pkl)",
                                    data=model_bytes,
                                    file_name="priority_final_model.pkl",
                                    mime="application/octet-stream"
                                )
                            
                            with col2:
                                # Download vectorizer
                                vectorizer_bytes = pickle.dumps(vectorizer)
                                st.download_button(
                                    label="📥 Download Vectorizer (.pkl)",
                                    data=vectorizer_bytes,
                                    file_name="priority_final_vectorizer.pkl",
                                    mime="application/octet-stream"
                                )
                            
                            st.info("""
                            **Next Steps:**
                            1. Download both files above
                            2. Replace the files in your `suggestion_demo` folder
                            3. Restart the application
                            4. Your AI will now use the updated model!
                            """)
                            
                        except Exception as e:
                            st.error(f"❌ Training failed: {e}")
        
        except Exception as e:
            st.error(f"❌ Error loading file: {e}")

with tab2:
    st.subheader("📊 Current Model Information")
    
    try:
        # Try to load current model
        with open('priority_final_model.pkl', 'rb') as f:
            model = pickle.load(f)
        with open('priority_final_vectorizer.pkl', 'rb') as f:
            vectorizer = pickle.load(f)
        
        st.success("✅ Models loaded successfully")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Model Type", "Gradient Boosting")
            st.metric("Feature Count", vectorizer.max_features)
        with col2:
            st.metric("Estimators", getattr(model, 'n_estimators', 'N/A'))
            st.metric("N-gram Range", str(vectorizer.ngram_range))
        
        st.write("**Model Parameters:**")
        if hasattr(model, 'get_params'):
            params = model.get_params()
            st.json(params)
    
    except FileNotFoundError:
        st.warning("⚠️ Model files not found. Upload training data to create a new model.")
    except Exception as e:
        st.error(f"❌ Error loading model: {e}")

with tab3:
    st.subheader("📝 Data Format Guide")
    
    st.markdown("""
    ### Required Excel Format
    
    Your Excel file must have exactly 2 columns:
    
    | Suggestion | Priority |
    |------------|----------|
    | Term Life Insurance for employees | High |
    | Office uniforms with branding | High |
    | Digital appointment letters | Medium |
    | Hybrid work schedule | Low |
    
    ### Priority Levels
    
    - **High**: Strategic initiatives, important policies, employee welfare
    - **Medium**: Process improvements, digitalization, HR enhancements
    - **Low**: Nice-to-have features, minor improvements, optional changes
    
    ### Tips for Good Training Data
    
    1. **Minimum**: 30+ examples recommended
    2. **Balance**: Try to have examples from all priority levels
    3. **Quality**: Clear, descriptive suggestions work best
    4. **Consistency**: Use consistent priority definitions
    
    ### Download Template
    """)
    
    # Create template
    template_df = pd.DataFrame({
        'Suggestion': [
            'Term Life Insurance for OTR Team visiting high-risk environments',
            'Office Uniform with company branding for all employees',
            'Digital appointment letters to replace paper',
            'Hybrid work schedule for employees',
            'Add more plants in office cafeteria'
        ],
        'Priority': ['High', 'High', 'Medium', 'Low', 'Low']
    })
    
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        template_df.to_excel(writer, index=False, sheet_name='Training Data')
    
    st.download_button(
        label="📥 Download Template Excel",
        data=buffer.getvalue(),
        file_name="training_data_template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

st.divider()
st.caption("🤖 AI Model Retraining Portal | Keep your model up-to-date with new data")

