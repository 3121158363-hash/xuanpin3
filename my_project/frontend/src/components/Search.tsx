// frontend/src/components/Search.tsx
import { useState } from 'react';
import { KeywordSearchDetail } from '../types';
import searchService from '../services/searchService';

const Search = () => {
  const [keyword, setKeyword] = useState('');
  const [searchResult, setSearchResult] = useState<KeywordSearchDetail | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!keyword) return;

    setLoading(true);
    try {
      const response = await searchService.createSearch(keyword);
      setSearchResult(response.data);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <input
        type="text"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        placeholder="Enter a keyword"
      />
      <button onClick={handleSearch} disabled={loading}>
        {loading ? 'Searching...' : 'Search'}
      </button>

      {searchResult && (
        <div>
          <h2>{searchResult.keyword}</h2>
          <ul>
            {searchResult.products.map((product) => (
              <li key={product.id}>
                <a href={product.product_url}>{product.product_name}</a>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default Search;
