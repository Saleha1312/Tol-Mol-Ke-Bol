const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export default function ProductCard({ product, isLowest, searchQuery }) {
    const buyUrl = `${API_BASE_URL}/api/affiliate/redirect?store=${encodeURIComponent(product.store)}&product=${encodeURIComponent(product.title)}&url=${encodeURIComponent(product.link || '')}&search_query=${encodeURIComponent(searchQuery || '')}`;

    return (
        <div className={`product-card ${isLowest ? 'product-card--lowest' : ''}`}>
            {isLowest && <div className="product-badge">🏷️ Lowest Price</div>}
            <img
                src={product.image}
                alt={product.title}
                className="product-image"
                onError={(e) => {
                    e.target.src =
                        'data:image/svg+xml;charset=UTF-8,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20width%3D%22300%22%20height%3D%22300%22%20viewBox%3D%220%200%20300%20300%22%3E%3Crect%20width%3D%22300%22%20height%3D%22300%22%20fill%3D%22%23f3f4f6%22%2F%3E%3Ctext%20x%3D%2250%25%22%20y%3D%2250%25%22%20dominant-baseline%3D%22middle%22%20text-anchor%3D%22middle%22%20fill%3D%22%239ca3af%22%20font-family%3D%22sans-serif%22%20font-size%3D%2214%22%3EProduct%20Image%3C%2Ftext%3E%3C%2Fsvg%3E';
                }}
            />
            <div className="product-info">
                <div className="product-store">{product.store}</div>
                <div className="product-title">{product.title}</div>
                <div className="product-price-row">
                    <div className={`product-price ${product.verified ? 'product-price--verified' : ''}`}>
                        {product.price_display || `₹${product.price.toFixed(2)}`}
                    </div>
                    {product.verified && <span className="verified-badge">✓ Exact</span>}
                </div>
                <a
                    href={buyUrl}
                    target="_blank"
                    rel="noopener noreferrer nofollow sponsored"
                    className="product-btn"
                    aria-label={`Buy ${product.title} from ${product.store}`}
                >
                    Buy Now →
                </a>
            </div>
        </div>
    );
}
