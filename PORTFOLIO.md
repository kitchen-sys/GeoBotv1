# Portfolio Website

A modern, responsive portfolio website showcasing projects, AI models, and professional links.

## Features

- **Modern Design**: Clean, professional interface with smooth animations
- **Responsive**: Works perfectly on desktop, tablet, and mobile devices
- **Fast Performance**: Optimized assets and lazy loading
- **Dark Theme**: Easy on the eyes with a beautiful dark color scheme
- **Interactive**: Smooth scrolling, hover effects, and animations

## Sections

1. **Hero**: Eye-catching landing section with call-to-action buttons
2. **Projects**: Showcase your work including the PowerSchool Janitor Agent
3. **AI Models**: Highlight your machine learning models and data science work
4. **Connect**: Links to GitHub, Discord, and AI model repositories

## Deployment to Netlify

### Option 1: Deploy via Git (Recommended)

1. Push your code to GitHub
2. Go to [Netlify](https://app.netlify.com)
3. Click "Add new site" → "Import an existing project"
4. Connect your GitHub repository
5. Configure build settings:
   - Build command: (leave empty)
   - Publish directory: `public`
6. Click "Deploy site"

### Option 2: Drag and Drop

1. Go to [Netlify](https://app.netlify.com)
2. Drag and drop the `public` folder onto the Netlify dashboard
3. Your site is live!

### Custom Domain Setup

1. In Netlify, go to "Domain settings"
2. Click "Add custom domain"
3. Enter your domain name
4. Follow the DNS configuration instructions
5. Wait for DNS propagation (usually 24-48 hours)

## Customization

### Update Your Information

Edit `/public/index.html`:

1. **GitHub Links**: Replace `yourusername` with your GitHub username
   ```html
   <a href="https://github.com/yourusername" target="_blank">
   ```

2. **Discord Link**: Replace with your Discord server invite
   ```html
   <a href="https://discord.gg/yourserver" target="_blank">
   ```

3. **AI Models**: Add links to your HuggingFace, Replicate, or other model repositories
   ```html
   <a href="https://huggingface.co/yourusername" target="_blank">
   ```

4. **Add More Projects**: Copy and paste the project card template and update with your project details

### Update Colors

Edit `/public/styles.css` - modify the CSS variables at the top:

```css
:root {
    --primary-color: #6366f1;  /* Main brand color */
    --secondary-color: #ec4899; /* Accent color */
    /* ... other variables ... */
}
```

### Add New Sections

Follow the existing section pattern in `index.html`:

```html
<section id="new-section" class="section">
    <div class="container">
        <h2 class="section-title">New Section</h2>
        <!-- Your content here -->
    </div>
</section>
```

## File Structure

```
public/
├── index.html      # Main HTML file
├── styles.css      # All styling
├── script.js       # Interactive features
└── _redirects      # Netlify redirect rules

netlify.toml        # Netlify configuration
```

## Features to Add Later (Optional)

- [ ] Blog section with markdown support
- [ ] Contact form with Netlify Forms
- [ ] Project filtering/search
- [ ] Dark/light theme toggle
- [ ] Analytics integration
- [ ] SEO meta tags optimization
- [ ] Open Graph images for social sharing
- [ ] RSS feed for blog posts

## Performance

The site is optimized for performance:

- Minimal dependencies (no frameworks)
- Optimized CSS and JavaScript
- Proper caching headers
- Lazy loading for images
- Smooth animations with CSS transitions

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## License

MIT License - feel free to use this template for your own portfolio!
