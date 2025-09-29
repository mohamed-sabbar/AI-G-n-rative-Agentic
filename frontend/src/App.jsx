import { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [message, setMessage] = useState('');
  const [imageUrl, setImageUrl] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const inputRef = useRef(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleChange = (e) => {
    const value = e.target.value;
    setMessage(value);
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!message.trim()) {
      setError('Veuillez entrer une description');
      return;
    }

    setIsLoading(true);
    setError('');
    setImageUrl(''); // Reset l'image précédente immédiatement

    try {
      localStorage.setItem("request", message);
      const res = await axios.post("http://127.0.0.1:5000/generate", {
        request: message
      });
      
      console.log(res.data);
      
      // Ajouter un timestamp unique pour éviter le cache
      const timestamp = Date.now();
      const filename = "diagram.png"; 
      setImageUrl(`http://127.0.0.1:5000/get-image/${filename}?t=${timestamp}`);
      
    } catch (error) {
      console.error('Erreur:', error);
      setError('Erreur lors de la génération de l\'image');
    } finally {
      setIsLoading(false);
    }
  };

  // Fonction pour forcer le rechargement de l'image
  const reloadImage = () => {
    if (imageUrl) {
      const newImageUrl = imageUrl.split('?')[0] + `?t=${Date.now()}`;
      setImageUrl(newImageUrl);
    }
  };

  const hasContent = message.trim() !== '';

  return (
    <div className="app-container">
      <div className="header">
        <img className="logo-image" src="/logo.png" alt="Logo" />
        <h1 className="title">Générateur d'Images IA</h1>
        <p className="intro-text">
          Transformez vos idées en images avec l'intelligence artificielle
        </p>
      </div>

      <form className="form-container" onSubmit={handleSubmit}>
        <div className="input-group">
          <input
            ref={inputRef}
            type="text"
            placeholder="Décrivez l'image que vous souhaitez générer..."
            value={message}
            onChange={handleChange}
            disabled={isLoading}
            className="text-input"
          />
          
          {hasContent && (
            <button 
              type="submit" 
              className="generate-button"
              disabled={isLoading}
            >
              {isLoading ? 'Génération...' : 'Générer'}
            </button>
          )}
        </div>

        {error && <div className="error-message">{error}</div>}
      </form>

      {isLoading && (
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <p>Création de votre image en cours...</p>
        </div>
      )}

      {imageUrl && !isLoading && (
        <div className="image-result">
          <h3>Votre image générée :</h3>
          <div className="image-container">
            <img 
              src={imageUrl} 
              alt="Résultat IA" 
              className="generated-image"
              key={imageUrl} // Key unique pour forcer le re-render
              onError={() => {
                console.log("Erreur de chargement de l'image, tentative de rechargement...");
                reloadImage();
              }}
            />
            <div className="image-actions">
              <button 
                className="action-button"
                onClick={() => window.open(imageUrl.split('?')[0], '_blank')}
              >
                Voir en grand
              </button>
              <button 
                className="action-button"
                onClick={reloadImage}
              >
                Actualiser l'image
              </button>
              <button 
                className="action-button secondary"
                onClick={() => {
                  setMessage('');
                  setImageUrl('');
                  inputRef.current?.focus();
                }}
              >
                Nouvelle génération
              </button>
            </div>
          </div>
        </div>
      )}

      <footer className="footer">
        <p>Powered by AI • Génération instantanée • Qualité HD</p>
      </footer>
    </div>
  );
}

export default App;