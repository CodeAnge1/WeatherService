from psycopg import sql
from sqlalchemy import text
from sqlalchemy.orm import Session

POSSIBLE_ROLES = ["meteorologist", "analyst"]


def get_users(sess: Session):
    query = text("""
        SELECT 
        u.rolname AS username, 
        r.rolname AS role,
        u.rolcanlogin AS can_login 
        FROM pg_auth_members m 
        JOIN pg_roles u ON u.oid = m.member 
        JOIN pg_roles r ON r.oid = m.roleid
        WHERE r.rolname IN ('admin', 'meteorologist', 'analyst')
        AND m.inherit_option
        ;
    """)
    return sess.execute(query).all()


def user_exists(sess: Session, username: str) -> bool:
    query = text("""
        SELECT 
        u.rolname AS username, 
        r.rolname AS role,
        u.rolcanlogin AS can_login 
        FROM pg_auth_members m 
        JOIN pg_roles u ON u.oid = m.member 
        JOIN pg_roles r ON r.oid = m.roleid
        WHERE r.rolname IN ('meteorologist', 'analyst')
        AND m.inherit_option
        AND u.rolname = :username
        ;
    """)
    return sess.execute(query, {"username": username}).first() is not None


def create_user(sess: Session, username: str, password: str, role: str) -> None:
    if role not in POSSIBLE_ROLES:
        raise ValueError("Недопустимая роль")
    sess.execute(text("SET LOCAL ROLE admin"))
    stmt = sql.SQL("CREATE USER {} WITH PASSWORD {} IN ROLE {}").format(sql.Identifier(username), sql.Literal(password), sql.Identifier(role))
    sess.connection().connection.driver_connection.execute(stmt)


def delete_user(sess: Session, username: str) -> None:
    if not user_exists(sess, username):
        raise ValueError("Пользователь не найден или его невозможно удалить")

    sess.execute(text("SET LOCAL ROLE admin"))
    stmt = sql.SQL("DROP USER {}").format(sql.Identifier(username))
    sess.connection().connection.driver_connection.execute(stmt)


def set_user_can_login(sess: Session, username: str, can_login: bool = True) -> None:
    if not user_exists(sess, username):
        raise ValueError("Пользователь не существует")
    sess.execute(text("SET LOCAL ROLE admin"))
    stmt = sql.SQL("ALTER ROLE {} {}").format(sql.Identifier(username), sql.SQL("LOGIN" if can_login else "NOLOGIN"))
    sess.connection().connection.driver_connection.execute(stmt)


def block_user(sess: Session, username: str) -> None:
    set_user_can_login(sess, username, False)


def unblock_user(sess: Session, username: str) -> None:
    set_user_can_login(sess, username, True)


def change_password(sess: Session, new_passsword: str) -> None:
    stmt = sql.SQL("ALTER ROLE CURRENT_USER WITH PASSWORD {}").format(sql.Literal(new_passsword))
    sess.connection().connection.driver_connection.execute(stmt)
