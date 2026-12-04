using UnityEngine;

namespace Lessons.M6.Y2
{
    public class Enemy : MovingObject
    {
        public int maxHealth = 2;

        private int health;

        // Вызывается один раз при появлении врага
        void Start()
        {
            health = maxHealth;
        }

        // Получает урон от пули
        public void TakeDamage(int damage)
        {
            // Уже сбитый враг урон не получает
            if (health <= 0)
            {
                return;
            }

            health -= damage;

            if (health <= 0)
            {
                Die();
            }
        }

        // Гибель врага
        private void Die()
        {
            Destroy(gameObject);
        }

        // Вызывается, когда враг коснулся другого коллайдера
        void OnTriggerEnter2D(Collider2D other)
        {
            PlayerHealth player = other.GetComponent<PlayerHealth>();

            // Это не корабль игрока — летим дальше
            if (player == null)
            {
                return;
            }

            player.LoseLife();
            Destroy(gameObject);
        }
    }
}
