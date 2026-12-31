"""Every table in one place, so that Alembic and SQLAlchemy know them all."""

import app.modules.administration.models  # noqa: F401
import app.modules.enquiries.models  # noqa: F401
import app.modules.geography.models  # noqa: F401
import app.modules.identity.models  # noqa: F401
import app.modules.monetisation.models  # noqa: F401
import app.modules.notifications.models  # noqa: F401
import app.modules.properties.models  # noqa: F401
import app.modules.search.models  # noqa: F401
import app.modules.sellers.models  # noqa: F401
import app.modules.verification.models  # noqa: F401
