% backend/app/prolog/rules.pl
% Reglas para filtrado de candidatos. Los hechos `candidato/5` se generan en runtime
% desde el catálogo SQLite por `kb_builder.py`.
%
% candidato(MovieId, Genres, Language, Year, Watched).
%   - MovieId: atom
%   - Genres: lista de géneros como atoms
%   - Language: atom ('en', 'es', ...)
%   - Year: integer
%   - Watched: 'yes' o 'no'
%
% preferencias(FavGenres, Language, YearMin, YearMax) se asserta antes de consultar.

:- dynamic candidato/5.
:- dynamic preferencias/4.

% compatible/1: true si la película cumple las restricciones DURAS del PDF §5:
% idioma, año en rango, no-repetir. El género es preferencia BLANDA y vive
% en agent/ranking.py (rel_pref), no aquí — así la diversidad puede elevar
% películas de otros géneros como hace el ejemplo de Whiplash en el PDF.
compatible(MovieId) :-
    candidato(MovieId, _Genres, Lang, Year, Watched),
    Watched = no,
    preferencias(_FavGenres, PrefLang, YMin, YMax),
    Lang = PrefLang,
    Year >= YMin,
    Year =< YMax.

% candidatos/1: bag con todos los compatibles
candidatos(Ids) :-
    findall(M, compatible(M), Ids).
