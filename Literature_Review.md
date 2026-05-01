# 3. Literature Review / Related Work

## 3.1 Overview of Existing Research
The application of machine learning and computer vision to precision agriculture has been an active research domain for over a decade. Early foundational work focused on single-modal image-based disease detection using benchmark datasets. The PlantVillage dataset (Hughes & Salathé, 2015), containing 54,000+ images across 38 disease classes, became the standard benchmark for crop disease classification models. Most subsequent work trains variants of ResNet, VGG, or MobileNet on this dataset and reports accuracy figures exceeding 95% under controlled laboratory imaging conditions.

More recent studies have shifted focus toward real-world deployment challenges: models that perform well on clean, balanced benchmark datasets often degrade significantly in field conditions characterized by variable lighting, occlusion, blur, and compound disease manifestations. Research by Barbedo (2019) and Mohanty et al. (2016) highlighted this lab-to-field performance gap and called for more ecologically valid evaluation protocols.

## 3.2 Existing Machine Learning Models
ResNet variants (ResNet-50, ResNet-101) and MobileNet families are the standard backbone architectures for mobile crop vision applications, balancing inference speed and classification accuracy. EfficientNet (Tan & Le, 2019) introduced compound scaling as a more principled approach to model scaling, achieving superior accuracy-efficiency trade-offs across vision benchmarks.

In the NLP and LLM domain, transformer architectures (Vaswani et al., 2017) have enabled a new generation of agricultural advisory systems. GPT-4 and Gemini-class models have demonstrated strong performance on agricultural Q&A benchmarks when combined with retrieval mechanisms. CLIP (Radford et al., 2021) represents an emerging approach to agricultural RAG, enabling multimodal document retrieval that matches images to text descriptions of diseases.

## 3.3 Comparative Study of Previous Methods
Traditional sequential API call architectures — where disease detection, weather fetching, and market querying are performed serially — frequently encounter timeout failures in rural low-bandwidth network environments. Studies on multi-agent AI systems in agriculture (e.g., FarmBot AI, CropDoctor) demonstrate that single-modal advisory systems provide incomplete recommendations because they lack the contextual integration of market conditions and localized weather data into disease management advice.

Vernacular interface work, such as Avaaj Otalo (a farmer voice helpline in Gujarat), demonstrated that voice-first interfaces dramatically increase adoption among low-literacy users. However, these systems relied on rigid IVR logic rather than generative AI, severely limiting their conversational capability.

## 3.4 Research Gap
A synthesis of the reviewed literature identifies a critical and persistent integration gap. Existing systems excel in individual capabilities — either vision-based disease classification, or weather advisory, or market pricing — but no system successfully unifies all three in a low-latency, mobile-first, vernacular interface. Furthermore, the direct integration of computer vision diagnosis with downstream market-informed harvest timing recommendations (e.g., "your tomatoes have early blight; factor in that APMC prices for tomatoes are projected to peak in 3 weeks") represents an entirely novel contribution not addressed by any reviewed system.
