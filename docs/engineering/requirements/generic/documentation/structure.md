# Documentation structure requirements

These requirements apply to how the published documentation is organized:
which documents it holds, how the navigation groups them, and what the home
page gives the reader. The [rendering requirements](rendering.md) cover the
build and the presentation.

## Published content

### Reader documentation only

<span style="color: #D97706; font-weight: bold;">documentation-structure-published-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-structure-published-001` | Reader documentation only |

#### Definition

The published site, the PDF and the manual pages must hold reader documentation
only. Engineering requirements, product management documents, test records and
other internal documents must stay out of every published edition, including
the search index of the site.

#### Acceptance criteria

- Build the documentation and verify that every built page comes from a reader document.
- Search the built site and its search index for a heading that appears only in an internal document and verify that nothing matches.

## Navigation

### Navigation by reader goal

<span style="color: #D97706; font-weight: bold;">documentation-structure-navigation-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-structure-navigation-001` | Navigation by reader goal |

#### Definition

The site navigation must group pages by what the reader came to do, such as
getting started, completing a task, operating the product, and looking up a
fact. It must not mirror the layout of the source tree. Every published page
must appear in the navigation exactly once. A group of task guides must open
with an index page that lists each guide by the reader's goal.

#### Acceptance criteria

- Verify that each navigation group is titled with a reader goal or a kind of page.
- Compare the built pages with the navigation and verify that each page has exactly one entry.
- Open the index page of a group of task guides and verify that it lists every guide of the group by the goal it serves.

### Home page

<span style="color: #D97706; font-weight: bold;">documentation-structure-home-001</span>

#### Iterations

| Full requirement ID | Meaning |
| --- | --- |
| `documentation-structure-home-001` | Home page |

#### Definition

The home page must state in its opening paragraph what the product is and what
the reader does with it. It must explain how the documentation is organized and
tell a new reader where to start with an ordered list of links.

#### Acceptance criteria

- Read the home page alone and verify that it states what the product is and how the documentation is organized.
- Follow each link of the starting list in order and verify that each opens the page it names.
