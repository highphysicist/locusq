# ADR 0001: begin as a monorepo

**Status:** accepted

Core contracts, algorithms, resource models, and application adapters evolve
together during the alpha stage. A monorepo prevents incompatible duplicated
implementations. Packages may split after their APIs and release cycles become
independent.

